import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


@pytest.fixture
def sample_products():
    return [
        {"productId": "P1", "productName": "医疗数据集", "productType": "01",
         "industryName": "卫生和社会工作", "providerName": "甲医院", "dataSubject": "03",
         "price": None, "measures": [{"type": "1", "price": "100"}],
         "visitCount": 300, "useCount": 5, "publishTime": "2026-04-01 10:00:00",
         "dataSpaceStr": "卫生空间", "dataSpaces": ["卫生空间"], "productRegionName": "安徽"},
        {"productId": "P2", "productName": "免费公交数据", "productType": "01",
         "industryName": "交通运输", "providerName": "乙公司", "dataSubject": "03",
         "price": 0, "measures": [{"type": "2", "price": "0"}],
         "visitCount": 50, "useCount": 1, "publishTime": "2026-04-15 10:00:00",
         "dataSpaceStr": "城市空间", "dataSpaces": ["城市空间"], "productRegionName": "安徽"},
        {"productId": "P3", "productName": "面议具身数据", "productType": "02",
         "industryName": "制造业", "providerName": "甲医院", "dataSubject": "02",
         "price": None, "measures": [{"type": "7", "price": "0",
                                      "periodMethods": [{"price": "0", "period": "1"}]}],
         "visitCount": 10, "useCount": 0, "publishTime": "2026-10-01 10:00:00",
         "dataSpaceStr": "工业空间", "dataSpaces": ["工业空间"], "productRegionName": ""},
    ]


@pytest.fixture
def sample_spaces():
    return [
        {"spaceId": "S1", "spaceName": "卫生空间", "spaceType": 2,
         "spaceDescription": "x", "identityName": "甲医院", "memberCount": 10,
         "productCount": 30, "tradePriceCount": 5, "auditTime": "2026-01-01"},
        {"spaceId": "S2", "spaceName": "企业空间", "spaceType": 1,
         "spaceDescription": "y", "identityName": "乙公司", "memberCount": 3,
         "productCount": 8, "tradePriceCount": 0, "auditTime": "2026-02-01"},
    ]


@pytest.fixture
def sample_scenes():
    return [
        {"id": "C1", "name": "疾病预测", "industryName": "卫生和社会工作",
         "spaceName": "卫生空间", "identityName": "甲医院", "introduction": "z",
         "releaseTime": "2026-03-01", "visitCount": 20},
        {"id": "C2", "name": "设备运维", "industryName": "制造业",
         "spaceName": "工业空间", "identityName": "丙公司", "introduction": "w",
         "releaseTime": "2026-03-02", "visitCount": 8},
    ]
