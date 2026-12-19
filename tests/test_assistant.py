def test_assistant_page_renders_for_student(client):
    response = client.get("/assistant")
    assert response.status_code == 200
    assert b"AI Study Assistant" in response.data


def test_assistant_chat_reports_missing_gemini_key(client, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    response = client.post("/api/assistant/chat", json={"prompt": "Show my tasks"})
    assert response.status_code == 503
    assert b"Google Gemini API key" in response.data


def test_gemini_function_response_uses_user_role():
    from mcp_server.agent import _function_response_content

    content = _function_response_content("list_tasks", {"result": "[]"})

    assert content.role == "user"
    assert len(content.parts) == 1
