from idatafield_mcp import personal


def test_build_personal_analysis(monkeypatch):
    monkeypatch.setattr(personal.account, "get_profile", lambda c: {"userName": "u1", "id": "1", "mainOrg": ""})
    monkeypatch.setattr(personal.account, "transaction_summary", lambda c: {
        "currentMonth": {"orderAmount": 120.0, "shareAmount": 12.0, "orderCount": 2, "orderSuccessCount": 2},
        "lastMonth": {"orderAmount": 100.0, "shareAmount": 10.0, "orderCount": 1, "orderSuccessCount": 1}})
    monkeypatch.setattr(personal.account, "list_orders", lambda c, flag=0, page_size=100: {
        "records": [{"productName": "P", "providerName": "X", "orderStatus": "已完成"}] if flag == 0 else []})
    monkeypatch.setattr(personal.account, "usage_details", lambda c, page_size=100: {
        "total": 1, "records": [{"productName": "P", "useCount": 3}]})
    monkeypatch.setattr(personal.account, "account_summary", lambda c: {
        "invoiceHead": {"headName": "抬头"}, "paymentAccount": {"accountName": "账户"}})
    monkeypatch.setattr(personal.account, "my_spaces", lambda c, managed=False, page_size=100: {"total": 1, "records": []})
    monkeypatch.setattr(personal.account, "my_messages", lambda c: {"total": 5})
    a = personal.build_personal_analysis(None)
    m = a["metrics"]
    assert m["orderAmountThisMonth"] == 120.0
    assert m["orderAmountMoM"] == 20.0
    assert m["buyOrderCount"] == 1
    assert m["usageRecordCount"] == 1
    assert m["invoiceReady"] is True
    assert len(a["insights"]) >= 5
