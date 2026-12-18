export type TTopic =
  | 'threat'
  | 'control'
  | 'isolation'
  | 'anger'
  | 'physical'
  | 'sexual'
  | 'stalking'
  | 'money'
  | 'job'
  | 'documents'
  | 'rent'
  | 'housing'
  | 'medical'
  | 'family';

const TOPIC_PATTERNS: [TTopic, RegExp][] = [
  ['threat', /(협박|위협)/],
  ['sexual', /(성관계|성적인|잠자리|억지로\s*(요구|하려|만지)|싫다는데.*(요구|만지|하려))/],
  ['physical', /(때렸|때려|때리|(한테|에게)\s*맞|밀쳤|밀쳐|밀치|던졌|던져|던지|부쉈|부숴|부수)/],
  ['control', /(카드|통장|돈|월급|생활비).*(막|못\s*쓰|뺏|가져|가지고\s*있|안\s*줘|안\s*주|허락|따지|따져)/],
  [
    'isolation',
    /(못\s*만나게|연락.*(못\s*하게|막)|외출.*(못\s*하게|막)|휴대폰.*(검사|확인|뒤지|뒤져)|통화\s*기록|위치.*(추적|확인)|감시)/,
  ],
  ['stalking', /(찾아와|찾아오|집\s*앞|따라와|따라다|쫓아)/],
  ['anger', /(화를|소리를|소리\s*지|욕|무서)/],
  ['documents', /(서류|준비물|챙겨야|챙길|챙기)/],
  ['medical', /(병원비|치료비|수술비|입원비|약값|의료비)/],
  ['money', /(생활비|생계|돈이|돈도|굶|공과금)/],
  ['job', /(일이\s*줄|실직|해고|일자리|일을\s*못)/],
  ['rent', /(월세|주거급여)/],
  ['housing', /(전세|보증금|집\s*문제|집에서\s*나가|쫓겨|지낼\s*곳)/],
  ['family', /(가족|남편|아내|배우자|부모|엄마|아빠)/],
];

export const findTopic = (text: string) => TOPIC_PATTERNS.find(([, pattern]) => pattern.test(text))?.[0];

const SAFETY_TOPICS: TTopic[] = ['threat', 'control', 'isolation', 'anger', 'physical', 'sexual', 'stalking'];

export const isSafetyTopic = (topic?: TTopic) => topic !== undefined && SAFETY_TOPICS.includes(topic);
