from idatafield_mcp.constants import (
    classify_pricing, subject_label, product_type_label, space_type_label,
)


def test_pricing_paid():
    assert classify_pricing({"price": None, "measures": [{"type": "1", "price": "100"}]}) == "付费"


def test_pricing_free_zero_price():
    assert classify_pricing({"price": 0, "measures": [{"type": "2", "price": "0"}]}) == "免费"


def test_pricing_negotiable_type7():
    assert classify_pricing({"price": None, "measures": [{"type": "7", "price": "0"}]}) == "面议"


def test_pricing_paid_via_period():
    p = {"price": None, "measures": [{"type": "7", "price": "0",
                                     "periodMethods": [{"price": "50"}]}]}
    assert classify_pricing(p) == "付费"


def test_labels():
    assert subject_label("03") == "公共数据"
    assert product_type_label("01") == "数据集"
    assert space_type_label(2) == "行业数据空间"
    assert space_type_label(None) == "其他"
