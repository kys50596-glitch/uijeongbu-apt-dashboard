// 단지 상세정보(세대수·주차·관리비·커뮤니티 등) 수동/후속 연동 파일.
// 공공데이터포털 "공동주택 기본/상세 정보제공 서비스(V5)" 활용신청이 승인되면 자동 수집으로 대체할 수 있습니다.
// 키는 실거래 데이터의 단지명(aptNm)입니다. 예:
// window.APT_INFO = {
//   "이편한세상녹양역": { moveIn:"2020.10", households:1120, parking:1300, mgmtFee:"약 14만원(84㎡)", heating:"지역난방", builder:"DL이앤씨", community:"피트니스, 독서실, 어린이집, 작은도서관" }
// };
window.APT_INFO = window.APT_INFO || {};
