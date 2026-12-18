type TDocumentGuide = {
  where: string;
  steps: string[];
  links?: { label: string; url: string }[];
  isOnRequest?: boolean;
};

const GOV24 = { label: '정부24', url: 'https://www.gov.kr/' };
const HOMETAX = { label: '홈택스', url: 'https://www.hometax.go.kr/' };

export const DOCUMENT_GUIDES: Record<string, TDocumentGuide> = {
  '신분증': {
    where: '가지고 있는 것',
    steps: [
      '주민등록증, 운전면허증, 여권 중 하나를 챙겨요.',
      '주민등록증을 잃어버렸다면 주민센터나 정부24에서 다시 신청해요. 사진 1장이 필요해요.',
    ],
    links: [{ label: '주민등록증 재발급 안내', url: 'https://mois.go.kr/frt/sub/a06/b06/IDCard_3/screen.do' }, GOV24],
  },
  '임대차계약서 사본': {
    where: '집을 계약할 때 받은 서류',
    steps: [
      '주소, 보증금, 월세, 계약 기간이 보이게 모든 쪽을 복사해요.',
      '찾을 수 없다면 계약한 중개사무소나 집주인에게 사본을 부탁해 보세요.',
    ],
  },
  '통장 사본': {
    where: '은행 앱이나 은행 창구',
    steps: [
      '지원금을 받을 본인 이름의 통장으로 준비해요.',
      '은행 앱에서 통장 사본을 찾아 출력하거나, 종이 통장의 계좌번호가 보이는 쪽을 복사해요.',
    ],
  },
  '소득금액증명': {
    where: '홈택스, 정부24, 무인민원발급기',
    steps: ['홈택스나 정부24에 로그인해서 소득금액증명을 찾아 출력해요.'],
    links: [HOMETAX, GOV24],
    isOnRequest: true,
  },
  '고용임금확인서': {
    where: '일하는 곳',
    steps: ['일한 기간과 월급을 회사가 적고 서명해 주는 서류예요. 회사 담당자에게 부탁해요.'],
    links: [
      {
        label: '서울시 참고 양식 내려받기',
        url: 'https://housing.seoul.go.kr/site/main/file/download/uu/4dc335db03b6475f83a6ed7d0cc793d8',
      },
    ],
    isOnRequest: true,
  },
  '가족관계증명서': {
    where: '전자가족관계등록시스템, 주민센터',
    steps: ['전자가족관계등록시스템에 로그인해서 증명서 발급을 누르고 출력해요.'],
    links: [{ label: '전자가족관계등록시스템', url: 'https://efamily.scourt.go.kr/' }],
    isOnRequest: true,
  },
};
