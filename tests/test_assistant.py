def test_assistant_page_renders_for_student(client):
    response = client.get("/assistant")
    assert response.status_code == 200
    assert b"AI Study Assistant" in response.data


def test_assistant_chat_reports_missing_openai_key(client, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = client.post("/api/assistant/chat", json={"prompt": "Show my tasks"})
    assert response.status_code == 503
    assert b"not configured yet" in response.data
