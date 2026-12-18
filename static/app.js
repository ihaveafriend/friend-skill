(() => {
'use strict';
const TIERS = ['夯', '顶级', '人上人', 'NPC', '拉完了'];
const I18N = {
  zh: {
    slogan: '什么值得用', submitNew: '推荐新 Skill', tabDiscover: '发现', tabCommunity: '社区新帖 / 用户推荐',
    tagsLabel: '标签', clearTags: '清除标签', moreTags: '更多 ▾', lessTags: '收起 ▴', sortLabel: '排序',
    sortHeat: '热度（推荐帖数）', sortStars: 'GitHub 星数', sortUpdated: '最近更新', sortRating: '评级',
    loadMore: '加载更多', all: '全部', search: '搜 skill、平台或问题，比如「小红书」「MCP」',
    count: (n) => `共 ${n} 个项目`, expand: '展开详情', collapse: '收起',
    bottomInfo: (n) => `本页有 ${n} 个 NPC / 拉完了，已默认折叠`, expandAll: '展开全部 NPC 与拉完了', collapseAll: '收起全部 NPC 与拉完了',
    recPosts: '推荐帖', valuable: '有价值评论', created: '开发时间', updated: '最近更新', stars: 'GitHub 星数',
    detail: '详情', github: 'GitHub ↗', comments: '评论', noResult: '没有符合条件的项目', loading: '加载中…',
    voteHint: '点一下评级投票，再点一次取消，可随时改投', yourVote: '你投了', ratingLabel: '评级', initialRating: '初评', communityRating: '社区评级', votesToCommunity: (n) => `再有 ${n} 票后按社区投票定档`, reason: '初评依据',
    xPosts: 'X 推荐帖', xComments: 'X 有价值评论', siteComments: '站内评论', writeComment: '发表评论',
    nick: '昵称（可不填）', commentPh: '说说你的实测体验、踩过的坑或支持哪些平台…', send: '发布评论',
    tagExp: '实测体验', tagPit: '避坑缺点', tagPlat: '平台支持', noComments: '还没有站内评论，来抢沙发', noX: '暂无收录',
    submitTitle: '＋ 推荐新 Skill / 发帖', fTitle: '标题 / 项目名', fUrl: 'GitHub 或项目链接', fCat: '大类', fTags: '标签（用逗号分隔）',
    fTier: '你给它的评级', fReview: '推荐理由 / 使用体验', fNick: '昵称（可不填）', submitBtn: '发布', noCat: '不选',
    anon: '匿名', posted: '发布成功', commented: '评论已发布', voted: '投票成功', unvoted: '已取消投票', failed: '操作失败，请稍后再试',
    needText: '请填写内容', subCount: (n) => `共 ${n} 条用户推荐`, noSubs: '还没有用户推荐，点「＋ 推荐新 Skill」发第一条',
    by: '推荐人', related: '同类项目', tiers: { '夯': '夯', '顶级': '顶级', '人上人': '人上人', 'NPC': 'NPC', '拉完了': '拉完了' },
    footer: '评级来自初评 + 社区投票；X 评价摘录为收录到的真实原帖。', cat: '大类', initialTier: '推荐人初评', creditLabel: '出品人 X：', creditSuffix: '',
    signIn: '登录', signOut: '退出', adminBadge: '超管',
    authModalTitle: '登录 Friend Skill', authModalDesc: '登录后可发表评论、推荐新 Skill，你的投票与评论会绑定账号。',
    loginGoogle: '使用 Google 账号登录', loginX: '使用 X 账号登录', notConfiguredShort: '未配置',
    authNotCfgNote: '当前 OAuth 凭据尚未配置，配置完成后即可一键登录。',
    authErrNotCfg: '登录功能尚未配置 OAuth 凭据', authErrFailed: '登录未完成，请重试', signedOut: '已退出登录',
    loginToComment: '请先使用 Google 或 X 登录后评论', loginToSubmit: '请先使用 Google 或 X 登录后再发布推荐',
    accountBanned: '你的账号已被禁止发言', commentCooldown: '评论太快，请 30 秒后再试',
    commentDailyLimit: '今日评论已达上限（20 条）', duplicateComment: '请勿重复发送相同评论',
    deleteBtn: '删除', banBtn: '拉黑', confirmDelete: '确定删除这条评论吗？',
    confirmBan: '确定拉黑该用户并删除其所有评论吗？', deletedOk: '评论已删除', bannedOk: '已拉黑该用户并清理评论',
    mUpdated: '更新', mReplied: '回应', mArchived: '已归档', mNoReply: '暂无回应', mNoIssues: '暂无Issue',
    mJustNow: '刚刚', mHoursAgo: (n) => n + '小时前', mDaysAgo: (n) => n + '天前', mMonthsAgo: (n) => n + '个月前', mYearsAgo: (n) => n + '年前',
    mScore: '维护健康分', mLastPush: '最近推送', mCommits90: '近90天提交', mCommitsUnit: (n) => n + ' 次',
    mMedResp: 'Issue 首次响应中位', mRespRate: 'Issue 响应率', mHours: (n) => n + '小时', mDays: (n) => n + '天',
    mRuleNote: '硬门槛规则：不响应 Issue 或久不更新的项目，永远不可能评为「夯」。',
  },
  en: {
    slogan: 'What is worth using', submitNew: 'Recommend', tabDiscover: 'Discover', tabCommunity: 'Community picks',
    tagsLabel: 'Tags', clearTags: 'Clear tags', moreTags: 'More ▾', lessTags: 'Less ▴', sortLabel: 'Sort',
    sortHeat: 'Heat (X posts)', sortStars: 'GitHub stars', sortUpdated: 'Recently updated', sortRating: 'Rating',
    loadMore: 'Load more', all: 'All', search: 'Search skills, platforms… e.g. "MCP"',
    count: (n) => `${n} projects`, expand: 'Show details', collapse: 'Hide',
    bottomInfo: (n) => `${n} NPC / Bottom-tier on this page, collapsed by default`, expandAll: 'Expand all NPC & bottom-tier', collapseAll: 'Collapse all NPC & bottom-tier',
    recPosts: 'X posts', valuable: 'Useful comments', created: 'Created', updated: 'Updated', stars: 'GitHub stars',
    detail: 'Details', github: 'GitHub ↗', comments: 'Comments', noResult: 'No matching projects', loading: 'Loading…',
    voteHint: 'Tap a tier to vote, tap again to undo, switch anytime', yourVote: 'Your vote', ratingLabel: 'Rating', initialRating: 'Initial', communityRating: 'Community', votesToCommunity: (n) => `${n} more votes before community decides`, reason: 'Why',
    xPosts: 'X recommendation posts', xComments: 'Useful X comments', siteComments: 'Site comments', writeComment: 'Write a comment',
    nick: 'Nickname (optional)', commentPh: 'Share hands-on experience, pitfalls, or supported platforms…', send: 'Post comment',
    tagExp: 'Hands-on', tagPit: 'Pitfalls', tagPlat: 'Platforms', noComments: 'No comments yet — be the first', noX: 'None collected',
    submitTitle: '＋ Recommend a new skill / post', fTitle: 'Title / project name', fUrl: 'GitHub or project link', fCat: 'Category', fTags: 'Tags (comma separated)',
    fTier: 'Your rating', fReview: 'Why you recommend it', fNick: 'Nickname (optional)', submitBtn: 'Publish', noCat: 'None',
    anon: 'Anonymous', posted: 'Published', commented: 'Comment posted', voted: 'Vote saved', unvoted: 'Vote removed', failed: 'Failed, please try again',
    needText: 'Please enter some text', subCount: (n) => `${n} community picks`, noSubs: 'No community picks yet — be the first',
    by: 'By', related: 'Similar projects', tiers: { '夯': 'God-tier', '顶级': 'Top-tier', '人上人': 'Excellent', 'NPC': 'NPC', '拉完了': 'Bottom' },
    footer: 'Ratings = initial rating + community votes. X excerpts are real collected posts.', cat: 'Category', initialTier: 'Recommender rating', creditLabel: 'Created by ', creditSuffix: ' on X',
    signIn: 'Sign in', signOut: 'Sign out', adminBadge: 'Admin',
    authModalTitle: 'Sign in to Friend Skill', authModalDesc: 'Sign in to comment, recommend skills, and link votes to your account.',
    loginGoogle: 'Continue with Google', loginX: 'Continue with X', notConfiguredShort: 'Not set',
    authNotCfgNote: 'OAuth credentials are not configured yet; once added, sign-in works immediately.',
    authErrNotCfg: 'OAuth is not configured yet', authErrFailed: 'Sign-in failed, please try again', signedOut: 'Signed out',
    loginToComment: 'Please sign in with Google or X to comment', loginToSubmit: 'Please sign in with Google or X to submit',
    accountBanned: 'Your account has been banned from posting', commentCooldown: 'Too fast — please wait 30 seconds',
    commentDailyLimit: 'Daily comment limit reached (20)', duplicateComment: 'Duplicate comment ignored',
    deleteBtn: 'Delete', banBtn: 'Ban', confirmDelete: 'Delete this comment?',
    confirmBan: 'Ban this user and delete all their comments?', deletedOk: 'Comment deleted', bannedOk: 'User banned',
    mUpdated: 'Updated', mReplied: 'Replied', mArchived: 'Archived', mNoReply: 'No reply', mNoIssues: 'No issues',
    mJustNow: 'just now', mHoursAgo: (n) => n + 'h ago', mDaysAgo: (n) => n + 'd ago', mMonthsAgo: (n) => n + 'mo ago', mYearsAgo: (n) => n + 'y ago',
    mScore: 'Maintenance', mLastPush: 'Last push', mCommits90: '90d commits', mCommitsUnit: (n) => String(n),
    mMedResp: 'Median issue reply', mRespRate: 'Issue reply rate', mHours: (n) => n + 'h', mDays: (n) => n + 'd',
    mRuleNote: 'Hard rule: Projects that stop updating or ignore issues can never be rated S-tier (夯).',
  },
  ja: {
    slogan: '使う価値のあるもの', submitNew: 'おすすめ投稿', tabDiscover: '見つける', tabCommunity: 'コミュニティ推薦',
    tagsLabel: 'タグ', clearTags: 'タグをクリア', moreTags: 'もっと ▾', lessTags: '閉じる ▴', sortLabel: '並び替え',
    sortHeat: '人気（推薦ポスト数）', sortStars: 'GitHubスター', sortUpdated: '最近の更新', sortRating: '評価',
    loadMore: 'もっと見る', all: 'すべて', search: 'スキル・プラットフォームを検索',
    count: (n) => `${n} 件`, expand: '詳細を開く', collapse: '閉じる',
    bottomInfo: (n) => `このページの NPC / 論外 ${n} 件は折りたたみ表示`, expandAll: 'NPC・論外をすべて展開', collapseAll: 'NPC・論外をすべて閉じる',
    recPosts: '推薦ポスト', valuable: '有益コメント', created: '作成日', updated: '最終更新', stars: 'GitHubスター',
    detail: '詳細', github: 'GitHub ↗', comments: 'コメント', noResult: '条件に合う項目がありません', loading: '読み込み中…',
    voteHint: '評価をタップで投票、もう一度タップで取消、いつでも変更可', yourVote: 'あなたの投票', ratingLabel: '評価', initialRating: '初期評価', communityRating: 'コミュニティ評価', votesToCommunity: (n) => `あと ${n} 票でコミュニティ評価に切替`, reason: '初期評価の根拠',
    xPosts: 'X 推薦ポスト', xComments: 'X の有益コメント', siteComments: 'サイト内コメント', writeComment: 'コメントする',
    nick: 'ニックネーム（任意）', commentPh: '実際に使った感想、注意点、対応プラットフォームなど…', send: 'コメントを投稿',
    tagExp: '使用感', tagPit: '注意点', tagPlat: '対応環境', noComments: 'まだコメントはありません', noX: '収録なし',
    submitTitle: '＋ 新しいスキルをおすすめ / 投稿', fTitle: 'タイトル / プロジェクト名', fUrl: 'GitHub またはリンク', fCat: 'カテゴリ', fTags: 'タグ（カンマ区切り）',
    fTier: 'あなたの評価', fReview: 'おすすめ理由 / 使用感', fNick: 'ニックネーム（任意）', submitBtn: '投稿', noCat: '選択なし',
    anon: '匿名', posted: '投稿しました', commented: 'コメントしました', voted: '投票しました', unvoted: '投票を取り消しました', failed: '失敗しました。後でもう一度お試しください',
    needText: '内容を入力してください', subCount: (n) => `ユーザー推薦 ${n} 件`, noSubs: 'まだユーザー推薦はありません',
    by: '推薦者', related: '同じカテゴリ', tiers: { '夯': '神', '顶级': '最高', '人上人': '優秀', 'NPC': 'NPC', '拉完了': '論外' },
    footer: '評価＝初期評価＋コミュニティ投票。X の引用は収集した実在のポストです。', cat: 'カテゴリ', initialTier: '推薦者の評価', creditLabel: '制作者 X：', creditSuffix: '',
    signIn: 'ログイン', signOut: 'ログアウト', adminBadge: '管理者',
    authModalTitle: 'Friend Skill にログイン', authModalDesc: 'ログインするとコメント・おすすめ投稿・投票がアカウントに紐づきます。',
    loginGoogle: 'Google でログイン', loginX: 'X でログイン', notConfiguredShort: '未設定',
    authNotCfgNote: '現在 OAuth 認証情報が未設定です。設定完了後に利用できます。',
    authErrNotCfg: 'OAuth ログインはまだ設定されていません', authErrFailed: 'ログインに失敗しました', signedOut: 'ログアウトしました',
    loginToComment: 'コメントするには Google または X でログインしてください', loginToSubmit: '投稿するには Google または X でログインしてください',
    accountBanned: 'このアカウントは投稿が制限されています', commentCooldown: '連続投稿は30秒あけてください',
    commentDailyLimit: '本日のコメント上限（20件）に達しました', duplicateComment: '同じコメントは連続投稿できません',
    deleteBtn: '削除', banBtn: 'BAN', confirmDelete: 'このコメントを削除しますか？',
    confirmBan: 'このユーザーをBANし、全コメントを削除しますか？', deletedOk: 'コメントを削除しました', bannedOk: 'ユーザーをBANしました',
    mUpdated: '更新', mReplied: '返信', mArchived: 'アーカイブ', mNoReply: '返信なし', mNoIssues: 'Issueなし',
    mJustNow: 'たった今', mHoursAgo: (n) => n + '時間前', mDaysAgo: (n) => n + '日前', mMonthsAgo: (n) => n + 'ヶ月前', mYearsAgo: (n) => n + '年前',
    mScore: '保守スコア', mLastPush: '最終プッシュ', mCommits90: '直近90日コミット', mCommitsUnit: (n) => n + ' 回',
    mMedResp: 'Issue初回返信中央値', mRespRate: 'Issue返信率', mHours: (n) => n + '時間', mDays: (n) => n + '日',
    mRuleNote: '必須ルール：長期間更新がない、またはIssueに応答しないプロジェクトは絶対に「神」にはなりません。',
  },
  ko: {
    slogan: '쓸 만한 것만', submitNew: '추천하기', tabDiscover: '둘러보기', tabCommunity: '커뮤니티 추천',
    tagsLabel: '태그', clearTags: '태그 지우기', moreTags: '더보기 ▾', lessTags: '접기 ▴', sortLabel: '정렬',
    sortHeat: '인기 (추천 게시물 수)', sortStars: 'GitHub 스타', sortUpdated: '최근 업데이트', sortRating: '등급',
    loadMore: '더 불러오기', all: '전체', search: '스킬, 플랫폼 검색',
    count: (n) => `${n}개 프로젝트`, expand: '상세 펼치기', collapse: '접기',
    bottomInfo: (n) => `이 페이지의 NPC / 별로 ${n}개는 기본 접힘`, expandAll: 'NPC·별로 모두 펼치기', collapseAll: 'NPC·별로 모두 접기',
    recPosts: '추천 게시물', valuable: '유용한 댓글', created: '개발일', updated: '최근 업데이트', stars: 'GitHub 스타',
    detail: '상세', github: 'GitHub ↗', comments: '댓글', noResult: '조건에 맞는 프로젝트가 없습니다', loading: '불러오는 중…',
    voteHint: '등급을 눌러 투표, 다시 누르면 취소, 언제든 변경 가능', yourVote: '내 투표', ratingLabel: '등급', initialRating: '초기 등급', communityRating: '커뮤니티 등급', votesToCommunity: (n) => `${n}표 더 모이면 커뮤니티 등급 적용`, reason: '초기 등급 근거',
    xPosts: 'X 추천 게시물', xComments: 'X 유용한 댓글', siteComments: '사이트 댓글', writeComment: '댓글 쓰기',
    nick: '닉네임 (선택)', commentPh: '직접 써본 경험, 주의점, 지원 플랫폼 등을 적어주세요…', send: '댓글 등록',
    tagExp: '사용 후기', tagPit: '주의점', tagPlat: '지원 플랫폼', noComments: '아직 댓글이 없습니다', noX: '수집된 내용 없음',
    submitTitle: '＋ 새 스킬 추천 / 글쓰기', fTitle: '제목 / 프로젝트명', fUrl: 'GitHub 또는 링크', fCat: '카테고리', fTags: '태그 (쉼표로 구분)',
    fTier: '내 등급', fReview: '추천 이유 / 사용 후기', fNick: '닉네임 (선택)', submitBtn: '등록', noCat: '선택 안 함',
    anon: '익명', posted: '등록했습니다', commented: '댓글을 등록했습니다', voted: '투표했습니다', unvoted: '투표를 취소했습니다', failed: '실패했습니다. 잠시 후 다시 시도하세요',
    needText: '내용을 입력하세요', subCount: (n) => `커뮤니티 추천 ${n}개`, noSubs: '아직 커뮤니티 추천이 없습니다',
    by: '추천인', related: '같은 분류', tiers: { '夯': '갓', '顶级': '최상', '人上人': '우수', 'NPC': 'NPC', '拉完了': '별로' },
    footer: '등급 = 초기 등급 + 커뮤니티 투표. X 인용은 수집된 실제 게시물입니다.', cat: '분류', initialTier: '추천인 등급', creditLabel: '제작자 X: ', creditSuffix: '',
    signIn: '로그인', signOut: '로그아웃', adminBadge: '관리자',
    authModalTitle: 'Friend Skill 로그인', authModalDesc: '로그인하면 댓글 작성, 스킬 추천, 투표가 계정에 연동됩니다.',
    loginGoogle: 'Google로 계속하기', loginX: 'X로 계속하기', notConfiguredShort: '미설정',
    authNotCfgNote: '아직 OAuth 자격 증명이 설정되지 않았습니다. 설정 후 바로 이용할 수 있습니다.',
    authErrNotCfg: 'OAuth 로그인이 아직 설정되지 않았습니다', authErrFailed: '로그인에 실패했습니다', signedOut: '로그아웃했습니다',
    loginToComment: '댓글을 작성하려면 Google 또는 X로 로그인하세요', loginToSubmit: '추천을 등록하려면 Google 또는 X로 로그인하세요',
    accountBanned: '차단된 계정이라 작성할 수 없습니다', commentCooldown: '30초 후에 다시 댓글을 작성해 주세요',
    commentDailyLimit: '오늘 댓글 한도(20개)에 도달했습니다', duplicateComment: '같은 댓글을 연속으로 보낼 수 없습니다',
    deleteBtn: '삭제', banBtn: '차단', confirmDelete: '이 댓글을 삭제할까요?',
    confirmBan: '이 사용자를 차단하고 모든 댓글을 삭제할까요?', deletedOk: '댓글을 삭제했습니다', bannedOk: '사용자를 차단했습니다',
    mUpdated: '업데이트', mReplied: '응답', mArchived: '보관됨', mNoReply: '응답 없음', mNoIssues: 'Issue 없음',
    mJustNow: '방금', mHoursAgo: (n) => n + '시간 전', mDaysAgo: (n) => n + '일 전', mMonthsAgo: (n) => n + '개월 전', mYearsAgo: (n) => n + '년 전',
    mScore: '유지보수 점수', mLastPush: '최근 푸시', mCommits90: '최근 90일 커밋', mCommitsUnit: (n) => n + '회',
    mMedResp: 'Issue 첫 응답 중앙값', mRespRate: 'Issue 응답률', mHours: (n) => n + '시간', mDays: (n) => n + '일',
    mRuleNote: '필수 규칙: 오랫동안 업데이트되지 않거나 Issue에 응답하지 않는 프로젝트는 절대 최고 등급이 될 수 없습니다.',
  },
};

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmtNum = (n) => (n ?? 0).toLocaleString('en-US');
const tierIdx = (t) => Math.max(0, TIERS.indexOf(t));

const state = {
  lang: localStorage.getItem('sh_lang') || 'zh',
  tab: 'discover', category: 'tier:夯', tags: [], q: '', sort: 'heat', page: 1, pageSize: 20,
  items: [], total: 0, hasMore: false, expandAllBottom: false, detailKey: null, detailData: null,
  commentTag: '', subTier: '人上人', subs: [], subTotal: 0, catTotal: 0, tierCounts: {},
  user: null, providers: { google: false, x: false },
};
if (!I18N[state.lang]) state.lang = 'zh';
const T = () => I18N[state.lang];
const catName = (c) => (c ? (c[state.lang] || c.zh || c.id) : '');
const tierLabel = (t) => T().tiers[t] || t;
let cats = [];
let tagList = [];

async function api(path, opts) {
  const r = await fetch(path, Object.assign({ credentials: 'same-origin', headers: { 'Content-Type': 'application/json' } }, opts || {}));
  let data = null;
  try { data = await r.json(); } catch (e) { /* ignore */ }
  if (!r.ok) { const err = new Error((data && typeof data.detail === 'string' && data.detail) || r.statusText); err.status = r.status; throw err; }
  return data;
}

let toastTimer;
function toast(msg) {
  const el = $('#toast'); el.textContent = msg; el.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { el.hidden = true; }, 1800);
}

// ---------------- 语言
function applyLang() {
  const t = T();
  document.documentElement.lang = { zh: 'zh-CN', en: 'en', ja: 'ja', ko: 'ko' }[state.lang];
  $$('[data-i18n]').forEach((el) => { const v = t[el.dataset.i18n]; if (typeof v === 'string') el.textContent = v; });
  $$('#langs button').forEach((b) => b.classList.toggle('on', b.dataset.lang === state.lang));
  $('#q').placeholder = t.search;
  $('#moreTags').textContent = $('#tags').closest('.tagbox').classList.contains('open') ? t.lessTags : t.moreTags;
}
$('#langs').addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  state.lang = b.dataset.lang; localStorage.setItem('sh_lang', state.lang);
  applyLang(); renderAuth(); renderCats(); renderTags(); renderList(); renderSubs(); fillSubCats(); renderTierPick();
  if (state.detailData) renderDetail(state.detailData);
});

// ---------------- 分类 / 标签
function filterQS(extra = {}) {
  const p = new URLSearchParams();
  if (state.tags.length) p.set('tags', state.tags.join(','));
  if (state.q) p.set('q', state.q);
  Object.entries(extra).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== '') p.set(k, v); });
  return p.toString();
}
function catFilterParams() {
  if (state.category === 'all') return {};
  if (state.category.startsWith('tier:')) return { tier: state.category.slice(5) };
  return { category: state.category };
}
async function loadCats() {
  const d = await api('/api/categories?' + filterQS());
  cats = d.categories; state.catTotal = d.total; state.tierCounts = d.tier_counts || {}; renderCats();
}
function renderCats() {
  const t = T();
  const hotCount = (state.tierCounts && state.tierCounts['夯']) || 0;
  const html = [
    '<button class="chip chip-hot ' + (state.category === 'tier:夯' ? 'on' : '') + '" data-cat="tier:夯">🔥 ' + esc(tierLabel('夯')) + '<b>' + fmtNum(hotCount) + '</b></button>',
    '<button class="chip ' + (state.category === 'all' ? 'on' : '') + '" data-cat="all">' + esc(t.all) + '<b>' + fmtNum(state.catTotal) + '</b></button>',
  ].concat(cats.map((c) => '<button class="chip ' + (state.category === c.id ? 'on' : '') + '" data-cat="' + esc(c.id) + '">' + esc(catName(c)) + '<b>' + fmtNum(c.count) + '</b></button>'));
  $('#cats').innerHTML = html.join('');
}
$('#cats').addEventListener('click', (e) => {
  const b = e.target.closest('[data-cat]'); if (!b) return;
  state.category = b.dataset.cat; state.page = 1; reloadAll();
});

async function loadTags() {
  const d = await api('/api/tags?' + filterQS(Object.assign(catFilterParams(), { limit: 80 })));
  tagList = d.tags; renderTags();
}
function renderTags() {
  const t = T();
  $('#tags').innerHTML = tagList.map((x) => `<button class="tag ${esc(x.group)} ${state.tags.includes(x.tag) ? 'on' : ''}" data-tag="${esc(x.tag)}">${state.tags.includes(x.tag) ? '✓ ' : ''}${esc(x.tag)}<small>${fmtNum(x.count)}</small></button>`).join('');
  $('#selinfo').textContent = state.tags.length ? state.tags.join(' + ') : '';
  $('#clearTags').hidden = !state.tags.length;
  $('#moreTags').textContent = $('#tags').closest('.tagbox').classList.contains('open') ? t.lessTags : t.moreTags;
}
$('#tags').addEventListener('click', (e) => {
  const b = e.target.closest('[data-tag]'); if (!b) return;
  const tag = b.dataset.tag;
  state.tags = state.tags.includes(tag) ? state.tags.filter((x) => x !== tag) : state.tags.concat([tag]);
  state.page = 1; reloadAll();
});
$('#clearTags').addEventListener('click', () => { state.tags = []; state.page = 1; reloadAll(); });
$('#moreTags').addEventListener('click', () => { $('#tags').closest('.tagbox').classList.toggle('open'); renderTags(); });

// ---------------- 搜索 / 排序
let qTimer;
$('#q').addEventListener('input', (e) => {
  $('#qclear').hidden = !e.target.value;
  clearTimeout(qTimer);
  qTimer = setTimeout(() => { state.q = e.target.value.trim(); state.page = 1; reloadAll(); }, 250);
});
$('#qclear').addEventListener('click', () => { $('#q').value = ''; $('#qclear').hidden = true; state.q = ''; state.page = 1; reloadAll(); });
$('#sort').addEventListener('change', (e) => { state.sort = e.target.value; state.page = 1; loadProjects(false); });

// ---------------- 列表
async function loadProjects(append) {
  const p = filterQS(Object.assign(catFilterParams(), { sort: state.sort, page: state.page, page_size: state.pageSize }));
  if (!append) $('#list').innerHTML = `<div class="empty">${esc(T().loading)}</div>`;
  const d = await api('/api/projects?' + p);
  state.items = append ? state.items.concat(d.items) : d.items;
  state.total = d.total; state.hasMore = d.has_more;
  renderList();
}
async function reloadAll() {
  try { await Promise.all([loadCats(), loadTags(), loadProjects(false)]); } catch (e) { toast(T().failed); console.error(e); }
}
$('#loadMore').addEventListener('click', () => { state.page += 1; loadProjects(true); });

function voteBar(it) {
  return `<div class="vote" data-key="${esc(it.key)}">` + TIERS.map((tr) =>
    `<button class="vb ${it.my_vote === tr ? 'mine' : ''}" data-tier="${esc(tr)}"><span class="vl">${esc(tierLabel(tr))}</span><span class="vn">${fmtNum(it.votes[tr] || 0)}</span></button>`).join('') + '</div>';
}
function badge(tier) { return `<span class="badge t${tierIdx(tier)}">${esc(tierLabel(tier))}</span>`; }
function catLabel(id) { const c = cats.find((x) => x.id === id); return c ? `<span class="cat-label">${esc(catName(c))}</span>` : ''; }
function tagChips(tags, max = 8) {
  return `<div class="ctags">` + (tags || []).slice(0, max).map((tg) => `<button class="tag" data-tag="${esc(tg)}">${esc(tg)}</button>`).join('') + `</div>`;
}

function daysSinceIso(iso) {
  if (!iso) return null;
  const ms = Date.now() - Date.parse(iso);
  if (!Number.isFinite(ms)) return null;
  return Math.max(0, ms / 86400000);
}
function fmtRelAgo(iso) {
  const t = T();
  const d = daysSinceIso(iso);
  if (d === null) return '-';
  const hrs = d * 24;
  if (hrs < 1) return t.mJustNow;
  if (hrs < 24) return t.mHoursAgo(Math.max(1, Math.round(hrs)));
  if (d < 30) return t.mDaysAgo(Math.max(1, Math.floor(d)));
  if (d < 365) return t.mMonthsAgo(Math.max(1, Math.floor(d / 30)));
  return t.mYearsAgo(Math.max(1, Math.floor(d / 365)));
}
function fmtRespDuration(hrs) {
  const t = T();
  if (hrs === null || hrs === undefined || !Number.isFinite(Number(hrs))) return '-';
  const h = Number(hrs);
  if (h < 1) return '<1h';
  if (h < 48) return t.mHours(h < 10 ? Number(h.toFixed(1)) : Math.round(h));
  return t.mDays(Number((h / 24).toFixed(1)));
}
function updatePill(it) {
  const t = T();
  if (it.is_archived) return '<span class="mpill m-red">🔴 ' + esc(t.mArchived) + '</span>';
  const iso = it.pushed_at || (it.updated ? it.updated + 'T00:00:00Z' : null);
  const d = iso ? daysSinceIso(iso) : (it.days_since_push != null ? Number(it.days_since_push) : null);
  if (d === null) return '';
  let cls = 'm-green', dot = '🟢';
  if (d > 90) { cls = 'm-red'; dot = '🔴'; }
  else if (d > 30) { cls = 'm-amber'; dot = '🟡'; }
  return '<span class="mpill ' + cls + '">' + dot + ' ' + esc(t.mUpdated) + ' ' + esc(fmtRelAgo(iso)) + '</span>';
}
function replyPill(it) {
  const t = T();
  if (it.issues_total === 0) return '<span class="mpill m-gray">⚪ ' + esc(t.mNoIssues) + '</span>';
  if (it.issues_total == null) return '';
  if (!it.last_issue_response_at) return '<span class="mpill m-red">🔴 ' + esc(t.mNoReply) + '</span>';
  const d = daysSinceIso(it.last_issue_response_at);
  let cls = 'm-green', dot = '🟢';
  if (d === null || d > 30) { cls = 'm-red'; dot = '🔴'; }
  else if (d > 7) { cls = 'm-amber'; dot = '🟡'; }
  return '<span class="mpill ' + cls + '">' + dot + ' ' + esc(t.mReplied) + ' ' + esc(fmtRelAgo(it.last_issue_response_at)) + '</span>';
}
function maintDetailHTML(d) {
  const t = T();
  const pushDate = (d.pushed_at || d.updated || '-').slice(0, 10);
  const c90 = d.commits_90d != null ? t.mCommitsUnit(fmtNum(d.commits_90d)) : '-';
  const med = d.issues_total === 0 ? t.mNoIssues : fmtRespDuration(d.issue_response_median_hours);
  const rate = d.issues_total === 0 ? t.mNoIssues : (d.issue_response_rate != null ? Math.round(d.issue_response_rate * 100) + '% (' + fmtNum(d.issues_total) + ')' : '0% (' + fmtNum(d.issues_total || 0) + ')');
  const sc = d.maintenance_score != null ? d.maintenance_score + '/100' : '-';
  return '<div class="maint-box">' +
    '<div class="maint-head"><div class="maint-pills">' + updatePill(d) + replyPill(d) + '</div><span class="maint-score">' + esc(t.mScore) + ' ' + esc(sc) + '</span></div>' +
    '<div class="maint-grid">' +
      '<div class="maint-cell"><span>' + esc(t.mLastPush) + '</span><b>' + esc(pushDate) + '</b></div>' +
      '<div class="maint-cell"><span>' + esc(t.mCommits90) + '</span><b>' + esc(c90) + '</b></div>' +
      '<div class="maint-cell"><span>' + esc(t.mMedResp) + '</span><b>' + esc(med) + '</b></div>' +
      '<div class="maint-cell"><span>' + esc(t.mRespRate) + '</span><b>' + esc(rate) + '</b></div>' +
    '</div>' +
    '<div class="maint-rule">' + esc(t.mRuleNote) + '</div>' +
  '</div>';
}
function cardBody(it) {
  const t = T();
  return '<div class="desc">' + esc(it.description) + '</div>' +
    '<div class="stats"><span class="st">⭐ <b>' + fmtNum(it.stars) + '</b></span><span class="st">' + esc(t.recPosts) + ' <b>' + fmtNum(it.rec_posts) + '</b></span>' +
      (it.valuable_comments ? '<span class="st">' + esc(t.valuable) + ' <b>' + it.valuable_comments + '</b></span>' : '') +
      '<span class="st">' + esc(t.created) + ' <b>' + esc(it.created || '-') + '</b></span>' + updatePill(it) + replyPill(it) + '</div>' +
    tagChips(it.tags) +
    voteBar(it) +
    '<div class="cardfoot"><a href="' + esc(it.github_url) + '" target="_blank" rel="noopener">' + esc(t.github) + '</a>' +
      '<div class="acts"><button class="linkbtn" data-open="' + it.id + '">💬 ' + esc(t.comments) + (it.site_comments ? ' ' + it.site_comments : '') + '</button><button class="linkbtn" data-open="' + it.id + '">' + esc(t.detail) + ' ›</button></div></div>';
}
function cardFull(it, i) {
  return `<div class="chead"><div class="rank">${i}</div><div class="cmain">
      <div class="cname" data-open="${it.id}">${esc(it.name)}${catLabel(it.category)}</div>
      <div class="crepo">${esc(it.repo)}</div></div>${badge(it.tier)}</div>` + cardBody(it);
}

function renderList() {
  const t = T();
  $('#count').textContent = t.count(state.total);
  const items = state.items;
  if (!items.length) { $('#list').innerHTML = `<div class="empty">${esc(t.noResult)}</div>`; $('#bottombar').hidden = true; $('#loadMore').hidden = true; return; }
  const bottoms = items.filter((x) => x.collapsed);
  const allOpen = bottoms.length > 0 && (state.expandAllBottom || bottoms.every((x) => x._open));
  $('#bottombar').hidden = bottoms.length === 0;
  $('#bottomInfo').textContent = t.bottomInfo(bottoms.length);
  $('#toggleBottom').textContent = allOpen ? t.collapseAll : t.expandAll;
  $('#list').innerHTML = items.map((it, idx) => {
    const i = idx + 1;
    if (it.collapsed) {
      const open = state.expandAllBottom || !!it._open;
      return `<article class="card collapsed ${open ? 'open' : ''}" data-id="${it.id}">
        <div class="crow"><span class="rank">${i}</span><span class="cname" data-open="${it.id}">${esc(it.name)}</span>${badge(it.tier)}
          <span class="stars">⭐ ${fmtNum(it.stars)}</span><button class="expand" data-toggle="${it.id}">${open ? esc(t.collapse) : esc(t.expand)}</button></div>
        <div class="full"><div class="crepo">${esc(it.repo)}${catLabel(it.category)}</div>${cardBody(it)}</div></article>`;
    }
    return `<article class="card" data-id="${it.id}">${cardFull(it, i)}</article>`;
  }).join('');
  $('#loadMore').hidden = !state.hasMore;
}
$('#toggleBottom').addEventListener('click', () => {
  const bottoms = state.items.filter((x) => x.collapsed);
  const allOpen = state.expandAllBottom || (bottoms.length && bottoms.every((x) => x._open));
  state.expandAllBottom = !allOpen;
  bottoms.forEach((x) => { x._open = false; });
  renderList();
});

$('#list').addEventListener('click', (e) => {
  const tg = e.target.closest('[data-toggle]');
  if (tg) {
    const it = state.items.find((x) => String(x.id) === tg.dataset.toggle);
    if (!it) return;
    if (state.expandAllBottom) { state.expandAllBottom = false; state.items.forEach((x) => { if (x.collapsed) x._open = true; }); it._open = false; }
    else it._open = !it._open;
    renderList();
    return;
  }
  const tag = e.target.closest('.ctags [data-tag]');
  if (tag) { const v = tag.dataset.tag; if (!state.tags.includes(v)) state.tags.push(v); state.page = 1; reloadAll(); window.scrollTo({ top: 0, behavior: 'smooth' }); return; }
  const vb = e.target.closest('.vb');
  if (vb) { doVote(vb.closest('.vote').dataset.key, vb.dataset.tier); return; }
  const op = e.target.closest('[data-open]');
  if (op) openDetail(op.dataset.open);
});

// ---------------- 投票
const pidOf = (key) => (key.startsWith('s:') ? 's-' + key.slice(2) : key.slice(2));
async function doVote(key, tier) {
  try {
    const d = await api(`/api/projects/${encodeURIComponent(pidOf(key))}/vote`, { method: 'POST', body: JSON.stringify({ tier }) });
    applyVote(key, d);
    loadCats().catch(() => {});
    toast(d.action === 'removed' ? T().unvoted : T().voted);
  } catch (e) { toast(T().failed); }
}
function applyVote(key, d) {
  const upd = (it) => { if (it && it.key === key) { it.votes = d.votes; it.my_vote = d.my_vote; it.tier = d.tier; it.tier_source = d.tier_source; if ('collapsed' in it || d.collapsed !== undefined) it.collapsed = d.collapsed; if (it.collapsed) it._open = true; } };
  state.items.forEach(upd); state.subs.forEach((s) => { if (s.key === key) { s.votes = d.votes; s.my_vote = d.my_vote; s.tier = d.tier; s.tier_source = d.tier_source; } });
  if (state.detailData && state.detailData.key === key) { const dd = state.detailData; dd.votes = d.votes; dd.my_vote = d.my_vote; dd.tier = d.tier; dd.tier_source = d.tier_source; dd.collapsed = d.collapsed; renderDetail(dd); }
  renderList(); renderSubs();
}

// ---------------- 详情
async function openDetail(id, push = true) {
  const t = T();
  $('#detailOverlay').hidden = false; document.body.style.overflow = 'hidden';
  $('#detailBody').innerHTML = `<div class="empty">${esc(t.loading)}</div>`;
  try {
    const d = await api('/api/projects/' + encodeURIComponent(id));
    state.detailData = d; state.detailKey = d.key; state.commentTag = '';
    $('#detailTitle').textContent = d.name || d.title || '';
    renderDetail(d);
    $('#detailBody').scrollTop = 0;
    if (push) history.pushState({ detail: id }, '', '/p/' + encodeURIComponent(id));
  } catch (e) { $('#detailBody').innerHTML = `<div class="empty">404</div>`; }
}
function closeDetail(push = true) {
  $('#detailOverlay').hidden = true; document.body.style.overflow = '';
  state.detailData = null; state.detailKey = null;
  if (push && location.pathname.startsWith('/p/')) history.pushState({}, '', '/');
}
$('#detailClose').addEventListener('click', () => closeDetail());
$('#detailBack').addEventListener('click', () => closeDetail());
$('#detailOverlay').addEventListener('click', (e) => { if (e.target === $('#detailOverlay')) closeDetail(); });
window.addEventListener('popstate', () => {
  const m = location.pathname.match(/^\/p\/(.+)$/);
  if (m) openDetail(decodeURIComponent(m[1]), false); else if (!$('#detailOverlay').hidden) closeDetail(false);
});

const fmtTime = (s) => (s || '').replace('T', ' ').slice(0, 16);
function siteCommentHTML(c) {
  const t = T();
  const u = state.user;
  const canDel = !!(u && (u.is_admin || (c.user_id && c.user_id === u.id)));
  const canBan = !!(u && u.is_admin && c.user_id && c.user_id !== u.id);
  const av = c.user_avatar ? '<img class="cav" src="' + esc(c.user_avatar) + '" alt="" referrerpolicy="no-referrer">' : '';
  const pb = c.user_provider === 'x' ? '<span class="pbadge x">𝕏</span>' : (c.user_provider === 'google' ? '<span class="pbadge google">G</span>' : '');
  const mods = (canDel || canBan)
    ? '<span class="mod-acts">' + (canDel ? '<button type="button" class="mod-btn" data-del-comment="' + c.comment_id + '">' + esc(t.deleteBtn) + '</button>' : '') + (canBan ? '<button type="button" class="mod-btn ban" data-ban-user="' + c.user_id + '">' + esc(t.banBtn) + '</button>' : '') + '</span>'
    : '';
  return '<div class="citem" data-cid="' + c.comment_id + '" data-uid="' + (c.user_id || '') + '"><div class="meta">' + av + '<b>' + esc(c.nickname || t.anon) + '</b>' + pb + (c.tag ? '<span class="vt">' + esc(c.tag) + '</span>' : '') + '<span>' + esc(fmtTime(c.created_at)) + '</span>' + mods + '</div><div class="text">' + esc(c.text) + '</div></div>';
}

function renderDetail(d) {
  const t = T();
  const isSub = d.key.startsWith('s:');
  const pid = pidOf(d.key);
  let h = '';
  if (!isSub) {
    h += `<div class="d-title">${esc(d.name)} ${badge(d.tier)}</div>
      <div class="d-repo"><a href="${esc(d.github_url)}" target="_blank" rel="noopener">${esc(d.repo)}</a> · ${esc(t.cat)}：${esc(catName(d.category_names))}</div>
      <div class="d-desc">${esc(d.description)}</div>
      <a class="ghbtn" href="${esc(d.github_url)}" target="_blank" rel="noopener">${esc(t.github)}</a>
      <div class="kv"><div><span>${esc(t.stars)}</span><b>⭐ ${fmtNum(d.stars)}</b></div><div><span>${esc(t.recPosts)}</span><b>${fmtNum(d.rec_posts)}</b></div>
        <div><span>${esc(t.created)}</span><b>${esc(d.created || '-')}</b></div><div><span>${esc(t.updated)}</span><b>${esc(d.updated || '-')}</b></div></div>
      ${maintDetailHTML(d)}
      ${tagChips(d.tags, 20)}`;
  } else {
    h += `<div class="d-title">${esc(d.title)} ${badge(d.tier)}</div>
      <div class="d-repo">${d.repo_url ? `<a href="${esc(d.repo_url)}" target="_blank" rel="noopener">${esc(d.repo_url)}</a> · ` : ''}${esc(t.by)}：${esc(d.nickname || t.anon)} · ${esc(fmtTime(d.created_at))}</div>
      ${d.review ? `<div class="d-desc">${esc(d.review)}</div>` : ''}${tagChips(d.tags, 20)}`;
  }
  h += `<div class="sec-t"><span>${esc(t.ratingLabel)} ${badge(d.tier)}</span><small>${d.tier_source === 'community' ? esc(t.communityRating) + ' · ' : ''}${esc(t.initialRating)} ${esc(tierLabel(d.base_tier))}${d.vote_total < 5 ? ` · ${esc(t.votesToCommunity(5 - d.vote_total))}` : ''}</small></div>
    ${voteBar(d)}<div class="reason">${esc(t.voteHint)}${d.my_vote ? ` · ${esc(t.yourVote)}：${esc(tierLabel(d.my_vote))}` : ''}</div>
    ${d.rating_reason ? `<div class="reason">${esc(t.reason)}：${esc(d.rating_reason)}</div>` : ''}`;
  if (!isSub) {
    h += `<div class="sec-t"><span>${esc(t.xPosts)}</span><small>${(d.x_posts || []).length}</small></div>`;
    h += (d.x_posts || []).length ? d.x_posts.map((p) => `<div class="quote">${esc(p.text)}<span class="src">↗ <a href="${esc(p.url)}" target="_blank" rel="noopener">@${esc(p.author_handle)} · ${esc(p.created_at_sgt || '')}</a></span></div>`).join('') : `<div class="muted">${esc(t.noX)}</div>`;
    h += `<div class="sec-t"><span>${esc(t.xComments)}</span><small>${(d.x_comments || []).length}</small></div>`;
    h += (d.x_comments || []).length ? d.x_comments.map((c) => `<div class="quote"><span class="vt ${/弊端|安全|风险/.test(c.value_type || '') ? 'bad' : ''}">${esc(c.value_type || '')}</span>${esc(c.text)}${c.note ? `<span class="note">${esc(c.note)}</span>` : ''}<span class="src">↗ <a href="${esc(c.url)}" target="_blank" rel="noopener">@${esc(c.author_handle)} · ${esc(c.created_at_sgt || '')}</a></span></div>`).join('') : `<div class="muted">${esc(t.noX)}</div>`;
  }
  const cl = d.site_comment_list || [];
  h += `<div class="sec-t"><span>${esc(t.siteComments)}</span><small>${cl.length}</small></div>`;
  const oauthOn = !!(state.providers && (state.providers.google || state.providers.x));
  if (state.user && state.user.is_banned) {
    h += '<div class="login-gate"><p>' + esc(t.accountBanned) + '</p></div>';
  } else if (oauthOn && !state.user) {
    h += '<div class="login-gate"><p>' + esc(t.loginToComment) + '</p><button type="button" class="btn primary" data-open-auth="1">' + esc(t.signIn) + '</button></div>';
  } else {
    const defNick = state.user ? userLabel(state.user) : '';
    h += '<div class="commentbox form"><div style="font-weight:700;font-size:13px">' + esc(t.writeComment) + '</div><div class="tagpick" id="ctagpick">' +
      '<button type="button" data-ct="' + esc(t.tagExp) + '">' + esc(t.tagExp) + '</button><button type="button" data-ct="' + esc(t.tagPit) + '">' + esc(t.tagPit) + '</button><button type="button" data-ct="' + esc(t.tagPlat) + '">' + esc(t.tagPlat) + '</button></div>' +
      '<textarea id="ctext" rows="3" maxlength="2000" placeholder="' + esc(t.commentPh) + '"></textarea>' +
      '<div class="row2"><input id="cnick" maxlength="40" placeholder="' + esc(t.nick) + '" value="' + esc(defNick) + '"><button class="btn primary" id="csend" data-pid="' + esc(pid) + '">' + esc(t.send) + '</button></div></div>';
  }
  h += `<div id="clist" style="margin-top:8px">` + (cl.length ? cl.map(siteCommentHTML).join('') : `<div class="muted">${esc(t.noComments)}</div>`) + `</div>`;
  if (!isSub && (d.related || []).length) {
    h += `<div class="sec-t"><span>${esc(t.related)}</span></div><div class="ctags">` + d.related.map((r) => `<button class="tag" data-open="${r.id}">${esc(r.repo.split('/').pop())} ⭐${fmtNum(r.stars)}</button>`).join('') + `</div>`;
  }
  $('#detailBody').innerHTML = h;
  $$('#ctagpick button').forEach((b) => b.classList.toggle('on', b.dataset.ct === state.commentTag));
}

$('#detailBody').addEventListener('click', async (e) => {
  const vb = e.target.closest('.vb');
  if (vb) { doVote(vb.closest('.vote').dataset.key, vb.dataset.tier); return; }
  const ct = e.target.closest('[data-ct]');
  if (ct) { state.commentTag = state.commentTag === ct.dataset.ct ? '' : ct.dataset.ct; $$('#ctagpick button').forEach((b) => b.classList.toggle('on', b.dataset.ct === state.commentTag)); return; }
  const tg = e.target.closest('.ctags [data-tag]');
  if (tg) { const v = tg.dataset.tag; if (!state.tags.includes(v)) state.tags.push(v); state.page = 1; closeDetail(); reloadAll(); return; }
  const op = e.target.closest('[data-open]');
  if (op) { openDetail(op.dataset.open); return; }
  if (e.target.closest('[data-open-auth]')) { openAuth(); return; }
  const delBtn = e.target.closest('[data-del-comment]');
  if (delBtn) { await handleDeleteComment(Number(delBtn.dataset.delComment)); return; }
  const banBtn = e.target.closest('[data-ban-user]');
  if (banBtn) { await handleBanUser(Number(banBtn.dataset.banUser)); return; }
  const send = e.target.closest('#csend');
  if (send) {
    const text = $('#ctext').value.trim();
    if (!text) { toast(T().needText); return; }
    send.disabled = true;
    try {
      const d = await api('/api/projects/' + encodeURIComponent(send.dataset.pid) + '/comments', { method: 'POST', body: JSON.stringify({ text, nickname: $('#cnick').value.trim() || null, tag: state.commentTag || null, lang: state.lang }) });
      const dd = state.detailData; if (dd) { dd.site_comment_list = [d.comment].concat(dd.site_comment_list || []); dd.site_comments = d.site_comments; renderDetail(dd); }
      const it = state.items.find((x) => x.key === d.key); if (it) { it.site_comments = d.site_comments; renderList(); }
      const sb = state.subs.find((x) => x.key === d.key); if (sb) { sb.site_comments = d.site_comments; sb.comment_list = [d.comment].concat(sb.comment_list || []); renderSubs(); }
      toast(T().commented);
    } catch (err) {
      const m = err && err.message;
      if (m === 'login_required') { toast(T().loginToComment); openAuth(); }
      else if (m === 'account_banned') toast(T().accountBanned);
      else if (m === 'comment_cooldown') toast(T().commentCooldown);
      else if (m === 'comment_daily_limit') toast(T().commentDailyLimit);
      else if (m === 'duplicate_comment') toast(T().duplicateComment);
      else toast(T().failed);
    } finally { send.disabled = false; }
  }
});

// ---------------- 社区新帖
$$('#tabs button').forEach((b) => b.addEventListener('click', () => {
  state.tab = b.dataset.tab;
  $$('#tabs button').forEach((x) => x.classList.toggle('on', x === b));
  $('#discover').hidden = state.tab !== 'discover'; $('#community').hidden = state.tab !== 'community';
  if (state.tab === 'community') loadSubs();
}));

async function loadSubs() {
  try { const d = await api('/api/submissions?page_size=50'); state.subs = d.items; state.subTotal = d.total; renderSubs(); } catch (e) { toast(T().failed); }
}
function renderSubs() {
  const t = T();
  $('#subCount').textContent = t.subCount(state.subTotal || 0);
  if (!state.subs.length) { $('#subList').innerHTML = `<div class="empty">${esc(t.noSubs)}</div>`; return; }
  $('#subList').innerHTML = state.subs.map((s) => `<article class="card sub" data-key="${esc(s.key)}">
    <div class="chead"><div class="cmain"><div class="cname">${esc(s.title)}${catLabel(s.category)}</div>
      <div class="crepo">${s.repo_url ? `<a href="${esc(s.repo_url)}" target="_blank" rel="noopener">${esc(s.repo_url)}</a> · ` : ''}${esc(t.by)} ${esc(s.nickname || t.anon)} · ${esc(fmtTime(s.created_at))}</div></div>${badge(s.tier)}</div>
    ${s.review ? `<div class="review">${esc(s.review)}</div>` : ''}
    ${tagChips(s.tags)}
    ${voteBar(s)}
    <div class="cardfoot"><span class="muted">${esc(t.initialTier)}：${esc(tierLabel(s.initial_tier))}</span><button class="linkbtn" data-opensub="${esc(s.key)}">💬 ${esc(t.comments)}${s.site_comments ? ' ' + s.site_comments : ''}</button></div>
    ${(s.comment_list || []).length ? `<div style="margin-top:8px">${s.comment_list.slice(0, 3).map(siteCommentHTML).join('')}</div>` : ''}
  </article>`).join('');
}
$('#subList').addEventListener('click', async (e) => {
  const delBtn = e.target.closest('[data-del-comment]');
  if (delBtn) { await handleDeleteComment(Number(delBtn.dataset.delComment)); return; }
  const banBtn = e.target.closest('[data-ban-user]');
  if (banBtn) { await handleBanUser(Number(banBtn.dataset.banUser)); return; }
  const vb = e.target.closest('.vb');
  if (vb) { doVote(vb.closest('.vote').dataset.key, vb.dataset.tier); return; }
  const op = e.target.closest('[data-opensub]');
  if (op) openDetail('s-' + op.dataset.opensub.slice(2));
});

// ---------------- 推荐新 Skill 表单
function fillSubCats() {
  const cur = $('#subCat').value;
  $('#subCat').innerHTML = `<option value="">${esc(T().noCat)}</option>` + cats.map((c) => `<option value="${esc(c.id)}">${esc(catName(c))}</option>`).join('');
  $('#subCat').value = cur;
}
function renderTierPick() {
  $('#subTier').innerHTML = TIERS.map((tr) => `<button type="button" data-t="${esc(tr)}" class="${state.subTier === tr ? 'on' : ''}">${esc(tierLabel(tr))}</button>`).join('');
}
function openSubmit() {
  fillSubCats(); renderTierPick(); $('#submitErr').textContent = '';
  const oauthOn = !!(state.providers && (state.providers.google || state.providers.x));
  const needLogin = oauthOn && !state.user;
  $('#submitLoginGate').hidden = !needLogin;
  $('#submitFields').hidden = needLogin;
  if (state.user) {
    const f = $('#submitForm');
    if (f && f.nickname && !f.nickname.value) f.nickname.value = userLabel(state.user);
  }
  $('#submitOverlay').hidden = false; document.body.style.overflow = 'hidden';
}
function closeSubmit() { $('#submitOverlay').hidden = true; if ($('#detailOverlay').hidden) document.body.style.overflow = ''; }
$('#openSubmit').addEventListener('click', openSubmit);
$('#openSubmit2').addEventListener('click', openSubmit);
$('#submitClose').addEventListener('click', closeSubmit);
$('#submitOverlay').addEventListener('click', (e) => { if (e.target === $('#submitOverlay')) closeSubmit(); });
$('#subTier').addEventListener('click', (e) => { const b = e.target.closest('[data-t]'); if (!b) return; state.subTier = b.dataset.t; renderTierPick(); });
$('#submitForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const f = e.target;
  const title = f.title.value.trim();
  if (!title) { $('#submitErr').textContent = T().needText; return; }
  const tags = f.tags.value.split(/[,，、]/).map((x) => x.trim()).filter(Boolean);
  try {
    await api('/api/submissions', { method: 'POST', body: JSON.stringify({ title, repo_url: f.repo_url.value.trim() || null, category: f.category.value || null, tags, initial_tier: state.subTier, review: f.review.value.trim() || null, nickname: f.nickname.value.trim() || null, lang: state.lang }) });
    f.reset(); closeSubmit(); toast(T().posted);
    state.tab = 'community'; $$('#tabs button').forEach((x) => x.classList.toggle('on', x.dataset.tab === 'community'));
    $('#discover').hidden = true; $('#community').hidden = false; loadSubs(); window.scrollTo({ top: 0 });
  } catch (err) { $('#submitErr').textContent = (err && err.message) || T().failed; }
});

// ---------------- 登录 & 超管审核
function userLabel(u) {
  if (!u) return '';
  if (u.provider === 'x' && u.handle) return '@' + u.handle.replace(/^@/, '');
  return u.display_name || u.handle || 'User';
}
function renderAuth() {
  const t = T();
  const slot = $('#authSlot');
  if (!slot) return;
  if (!state.user) {
    slot.innerHTML = '<button class="auth-btn" id="openAuth">' + esc(t.signIn) + '</button>';
  } else {
    const u = state.user;
    const lbl = userLabel(u);
    const av = u.avatar_url
      ? '<img class="uav" src="' + esc(u.avatar_url) + '" alt="" referrerpolicy="no-referrer">'
      : '<span class="uav">' + esc((lbl || 'U').replace(/^@/, '').slice(0, 1).toUpperCase()) + '</span>';
    slot.innerHTML = '<span class="user-pill">' + av + '<span class="uname">' + esc(lbl) + '</span>' + (u.is_admin ? '<span class="admin-badge">' + esc(t.adminBadge) + '</span>' : '') + '</span><button class="logout-btn" id="doLogout">' + esc(t.signOut) + '</button>';
  }
  const gOn = !!(state.providers && state.providers.google);
  const xOn = !!(state.providers && state.providers.x);
  if ($('#googleSoon')) $('#googleSoon').hidden = gOn;
  if ($('#xSoon')) $('#xSoon').hidden = xOn;
  if ($('#authNotCfgNote')) $('#authNotCfgNote').hidden = gOn && xOn;
}
async function loadMe() {
  try {
    const d = await api('/api/auth/me');
    state.user = d.user || null;
    state.providers = d.providers || { google: false, x: false };
  } catch (e) { state.user = null; }
  renderAuth();
}
function openAuth() {
  renderAuth();
  const nxt = encodeURIComponent(location.pathname || '/');
  $('#btnGoogleLogin').href = '/api/auth/google/login?next=' + nxt;
  $('#btnXLogin').href = '/api/auth/x/login?next=' + nxt;
  $('#authOverlay').hidden = false;
  document.body.style.overflow = 'hidden';
}
function closeAuth() {
  $('#authOverlay').hidden = true;
  if ($('#detailOverlay').hidden && $('#submitOverlay').hidden) document.body.style.overflow = '';
}
$('#authSlot').addEventListener('click', async (e) => {
  if (e.target.closest('#openAuth')) { openAuth(); return; }
  if (e.target.closest('#doLogout')) {
    try {
      await api('/api/auth/logout', { method: 'POST' });
      state.user = null;
      renderAuth();
      if (state.detailData) renderDetail(state.detailData);
      renderSubs();
      toast(T().signedOut);
    } catch (err) { toast(T().failed); }
  }
});
$('#authClose').addEventListener('click', closeAuth);
$('#authOverlay').addEventListener('click', (e) => { if (e.target === $('#authOverlay')) closeAuth(); });
if ($('#submitLoginBtn')) $('#submitLoginBtn').addEventListener('click', () => { closeSubmit(); openAuth(); });
async function handleDeleteComment(cid) {
  if (!window.confirm(T().confirmDelete)) return;
  try {
    const url = (state.user && state.user.is_admin) ? '/api/admin/comments/' + cid : '/api/comments/' + cid;
    const d = await api(url, { method: 'DELETE' });
    if (state.detailData && state.detailData.key === d.project_key) {
      state.detailData.site_comment_list = (state.detailData.site_comment_list || []).filter((c) => c.comment_id !== cid);
      state.detailData.site_comments = d.site_comments;
      renderDetail(state.detailData);
    }
    const it = state.items.find((x) => x.key === d.project_key);
    if (it) { it.site_comments = d.site_comments; renderList(); }
    const sb = state.subs.find((x) => x.key === d.project_key);
    if (sb) { sb.site_comments = d.site_comments; sb.comment_list = (sb.comment_list || []).filter((c) => c.comment_id !== cid); renderSubs(); }
    toast(T().deletedOk);
  } catch (err) { toast(T().failed); }
}
async function handleBanUser(uid) {
  if (!window.confirm(T().confirmBan)) return;
  try {
    await api('/api/admin/users/' + uid + '/ban', { method: 'POST', body: JSON.stringify({ delete_comments: true }) });
    if (state.detailData) {
      state.detailData.site_comment_list = (state.detailData.site_comment_list || []).filter((c) => c.user_id !== uid);
      state.detailData.site_comments = state.detailData.site_comment_list.length;
      renderDetail(state.detailData);
    }
    state.subs.forEach((sb) => {
      if (sb.comment_list) sb.comment_list = sb.comment_list.filter((c) => c.user_id !== uid);
    });
    renderSubs();
    toast(T().bannedOk);
  } catch (err) { toast(T().failed); }
}
function checkAuthErrorParam() {
  const qs = new URLSearchParams(location.search);
  const err = qs.get('auth_error');
  if (!err) return;
  toast(err === 'not_configured' ? T().authErrNotCfg : T().authErrFailed);
  qs.delete('auth_error');
  const clean = location.pathname + (qs.toString() ? '?' + qs.toString() : '');
  history.replaceState({}, '', clean);
}

// ---------------- 启动
(async function init() {
  applyLang();
  $('#sort').value = state.sort;
  await loadMe();
  checkAuthErrorParam();
  loadSubs();
  await reloadAll();
  const m = location.pathname.match(/^\/p\/(.+)$/);
  if (m) openDetail(decodeURIComponent(m[1]), false);
})();
})();
