export type ChatEvent = CrisisEvent | CardsEvent | DoneEvent | ErrorEvent;

export interface MalcongApi {
  chatRequest?: ChatRequest;
  chatResponse?: ChatResponse;
  chatEvent?: ChatEvent;
  regionsResponse?: RegionsResponse;
  placesResponse?: PlacesResponse;
  safetyNetResponse?: SafetyNetResponse;
}
export interface ChatRequest {
  text: string;
  history?: Turn[];
  state?: ConvStateInput;
  guCode: string;
  dongCode?: string | null;
  demo?: DemoFlags;
}
export interface Turn {
  role: 'user' | 'assistant';
  text: string;
}
export interface ConvStateInput {
  concernRaised?: boolean;
  noCall?: boolean;
  docServiceId?: string | null;
  prepItems?: PrepItemsInput;
  summary?: string;
}
export interface PrepItemsInput {
  situationSummary?: string;
  questions?: string[];
}
export interface DemoFlags {
  demoMode?: boolean;
  forceLlmFail?: boolean;
}
export interface ChatResponse {
  crisis: Crisis;
  cards: (EmergencyCard | SafetyCard | DocumentCard | SupportCard)[];
  reply: string;
  followupQuestion: string | null;
  retryHint: boolean;
  quickReplies: string[];
  notice: string | null;
  state: ConvState;
  meta: Meta;
}
export interface Crisis {
  level: 'urgent' | 'concern' | 'none';
  category: string | null;
  noCall: boolean;
}
export interface EmergencyCard {
  id: string;
  source: Source;
  type: 'emergency';
  channels: Channel[];
  policeStation: Place | null;
}
export interface Source {
  name: string;
  checkedAt: string;
}
export interface Channel {
  kind: 'chat' | 'sms' | 'call' | 'web';
  name: string;
  phone: string | null;
  url: string | null;
  hours: string | null;
}
export interface Place {
  name: string;
  address: string;
  lat: number;
  lng: number;
}
export interface SafetyCard {
  id: string;
  source: Source;
  type: 'safety';
  title: string;
  channels: Channel[];
  firstSentence: string | null;
  firstSentenceIsFallback: boolean;
}
export interface DocumentCard {
  id: string;
  source: Source;
  type: 'document';
  serviceId: string;
  serviceName: string;
  bringDocs: DocItem[];
  writeDocs: DocItem[];
  applyRoute: string;
  applyUrl: string | null;
  center: Place | null;
  notice: string;
  verifyAt: string;
}
export interface DocItem {
  name: string;
  issueUrl: string | null;
  note: string | null;
}
export interface SupportCard {
  id: string;
  source: Source;
  type: 'support';
  serviceId: string;
  serviceName: string;
  summary: string | null;
  agency: string | null;
  phone: string | null;
  reason: string | null;
  nextAction: string | null;
  conditions: ConditionView[];
  verifyAt: string;
}
export interface ConditionView {
  condId: string;
  text: string;
  status: 'match' | 'mismatch' | 'unknown';
  question: string | null;
}
export interface ConvState {
  concernRaised: boolean;
  noCall: boolean;
  docServiceId: string | null;
  prepItems: PrepItems;
  summary: string;
}
export interface PrepItems {
  situationSummary: string;
  questions: string[];
}
export interface Meta {
  llmCalls: number;
  ms: number;
  tokens: number | null;
}
export interface CrisisEvent {
  type: 'crisis';
  crisis: Crisis;
}
export interface CardsEvent {
  type: 'cards';
  cards: (EmergencyCard | SafetyCard | DocumentCard | SupportCard)[];
}
export interface DoneEvent {
  type: 'done';
  reply: string;
  followupQuestion: string | null;
  retryHint: boolean;
  quickReplies: string[];
  notice: string | null;
  state: ConvState;
  meta: Meta;
}
export interface ErrorEvent {
  type: 'error';
  code: string;
  message: string;
}
export interface RegionsResponse {
  gus: Gu[];
  source: Source;
}
export interface Gu {
  code: string;
  name: string;
  dongs: Dong[];
}
export interface Dong {
  code: string;
  name: string;
}
export interface PlacesResponse {
  center: Place | null;
  policeStations: Place[];
  sources: Source[];
}
export interface SafetyNetResponse {
  districts: District[];
  centers: CounselingCenter[];
  sources: Source[];
}
export interface District {
  code: string;
  name: string;
  counselingCenterCount: number;
  nearest: NearestCenter | null;
  office: Place | null;
  population: number;
  centersPer100k: number;
}
export interface NearestCenter {
  id: string;
  distanceKm: number;
}
export interface CounselingCenter {
  id: string;
  name: string;
  kind: '가정폭력' | '성폭력';
  districtCode: string;
  address: string;
  phone: string;
  lat: number;
  lng: number;
}
export interface ConvStateInput1 {
  concernRaised?: boolean;
  noCall?: boolean;
  docServiceId?: string | null;
  prepItems?: PrepItemsInput;
  summary?: string;
}
export interface DemoFlags1 {
  demoMode?: boolean;
  forceLlmFail?: boolean;
}
export interface PrepItemsInput1 {
  situationSummary?: string;
  questions?: string[];
}
export interface PrepItems1 {
  situationSummary: string;
  questions: string[];
}
