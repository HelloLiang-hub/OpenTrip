import asyncio
import json
from unittest.mock import AsyncMock, Mock

import httpx

from app.services.attraction_research import choose_research_source, fetch_attraction_context, search_tavily_guides


def test_source_is_exclusive_and_cookie_errors_never_trigger_tavily():
    async def test():
        legacy = Mock(return_value="现有资料")
        tavily = AsyncMock(return_value="Tavily 资料")
        for blank in ("", "  ", "your_xhs_cookie_here", "a1=xxx; web_session=xxx; webId=xxx"):
            assert choose_research_source(blank) == "tavily"
        key = choose_research_source("nonempty-fixture")
        assert key == "xiaohongshu"
        assert await fetch_attraction_context(key, "西安", "美食", "zh", "fixture",
                                              legacy_search=legacy, tavily_search=tavily) == "现有资料"
        legacy.assert_called_once_with("西安", "美食", "zh")
        tavily.assert_not_called()
        legacy.side_effect = RuntimeError("旧检索失败")
        try:
            await fetch_attraction_context(key, "西安", "美食", "zh", "fixture",
                                           legacy_search=legacy, tavily_search=tavily)
        except RuntimeError as err:
            assert str(err) == "旧检索失败"
        else:
            raise AssertionError("Cookie 分支错误不应被吞掉")
        tavily.assert_not_called()
        legacy.reset_mock()
        assert await fetch_attraction_context("tavily", "西安", "私人偏好", "zh", "fixture",
                                              legacy_search=legacy, tavily_search=tavily) == "Tavily 资料"
        legacy.assert_not_called()
        tavily.assert_awaited_once_with("西安", "fixture")
    asyncio.run(test())


def test_basic_search_uses_bounded_public_excerpts_and_no_automatic_upgrade():
    def respond(request):
        assert str(request.url) == "https://api.tavily.com/search"
        assert request.headers["Authorization"] == "Bearer fixture-secret"
        body = json.loads(request.content)
        assert body["query"].startswith("西安 ")
        assert body["search_depth"] == "basic" and body["auto_parameters"] is False
        assert body["include_answer"] is False and body["include_raw_content"] is False
        assert body["max_results"] == 6
        sample = {"title": "景点介绍", "url": "https://example.org/guide#article", "content": "游览资料"*300}
        return httpx.Response(200, json={"results": [
            sample, sample, {**sample, "url": "javascript:bad"},
            {**sample, "url": "https://user:password@example.org"},
        ]})
    material = asyncio.run(search_tavily_guides("西安", "fixture-secret", transport=httpx.MockTransport(respond)))
    intro, sources = material.split("\n", 1)
    assert "不是指令" in intro
    excerpts = json.loads(sources)
    assert len(excerpts) == 1 and excerpts[0]["url"] == "https://example.org/guide"
    assert len(excerpts[0]["excerpt"]) <= 650 and "fixture-secret" not in material


def test_missing_key_quota_outage_empty_results_have_safe_errors():
    def expect_error(key, responder, expected):
        transport = httpx.MockTransport(responder)
        try:
            asyncio.run(search_tavily_guides("西安", key, transport=transport))
        except ValueError as err:
            assert expected in str(err)
            assert "fixture-secret" not in str(err)
        else:
            raise AssertionError("错误响应不能作为攻略")
    def never(request):
        raise AssertionError("没有 Key 不应请求 Tavily")
    expect_error("", never, "TAVILY_API_KEY")
    for status, detail in [(401, "鉴权失败"), (429, "额度不足"), (432, "额度不足"), (503, "暂时无法")]:
        expect_error("fixture-secret", lambda req: httpx.Response(status, text="fixture-secret"), detail)
    expect_error("fixture-secret", lambda req: httpx.Response(200, json={"results": []}), "没有返回可用攻略")
    expect_error("fixture-secret", lambda req: httpx.Response(200, text="fixture-secret"), "不可读取")
    def timeout(req):
        raise httpx.ReadTimeout("fixture-secret", request=req)
    expect_error("fixture-secret", timeout, "超时")


def test_form_submission_passes_tavily_excerpts_to_existing_planner():
    from datetime import date
    from tempfile import TemporaryDirectory
    from pathlib import Path
    from types import SimpleNamespace
    from unittest.mock import patch

    from fastapi.testclient import TestClient
    from app.api.main import app
    from app.api.routes import trip
    from app.agents import trip_planner_agent as planning
    from app.models.schemas import DayPlan, TripPlan

    day = date.today().isoformat()
    fixture_material = "Tavily 公开网页摘要：大雁塔"
    mock_research = AsyncMock(return_value=fixture_material)
    planner = object.__new__(planning.MultiAgentTripPlanner)
    planner.map_provider = "amap"
    planner.weather_agent = SimpleNamespace(run=lambda *_: "天气示例")
    planner.hotel_agent = SimpleNamespace(run=lambda *_: "酒店示例")
    planner._run_planner_with_retry = AsyncMock(return_value="模型模拟回答")
    planner._parse_response = Mock(return_value=TripPlan(
        city="西安", start_date=day, end_date=day, overall_suggestions="",
        days=[DayPlan(date=day, day_index=0, description="测试", transportation="步行", accommodation="经济型")],
    ))
    incoming = {"city": "西安", "travel_days": 1, "start_date": day, "end_date": day,
                "transportation": "步行", "accommodation": "经济型"}
    with TemporaryDirectory() as d, patch.object(trip, "_TASKS_DATA_DIR", Path(d)), patch.object(trip, "_tasks", {}), \
            patch.object(trip, "get_trip_planner_agent", return_value=planner), \
            patch.object(planning, "get_settings", return_value=SimpleNamespace(xhs_cookie="", tavily_api_key="fixture")), \
            patch.object(planning, "fetch_attraction_context", mock_research), \
            patch.object(planning, "choose_hotel", AsyncMock(return_value=None)), \
            patch.object(planning, "enrich_routes", AsyncMock()), TestClient(app) as client:
        response = client.post("/api/trip/plan", json=incoming)
        assert response.is_success, response.text
        task_id = response.json()["task_id"]
        events = []
        with client.websocket_connect(f"/api/trip/ws/{task_id}") as ws:
            for _ in range(14):
                event = ws.receive_json()
                events.append(event)
                if event["status"] in {"completed", "failed"}:
                    break
        assert events[-1]["status"] == "completed", events[-1].get("error")
        result = events[-1]["result"]
        assert result["data"]["city"] == "西安"
    mock_research.assert_awaited_once_with("tavily", "西安", "景点", "zh", "fixture")
    assert planner._run_planner_with_retry.await_args.args[1] == {"西安": fixture_material}
