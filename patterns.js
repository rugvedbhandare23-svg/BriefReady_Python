/* Generated from the Python engine's compiled patterns. */
const PAT={
 "D": {
  "scope": {
   "l": "Pages / screens",
   "w": 5,
   "c": "\\b(?:\\d+|one|two|three|four|five|six|seven|eight|nine|ten|single)[- ]?(?:main |core |more |basic )?(?:pages?|screens?|sections?)\\b|\\b(?:landing page|one-pager|homepage)\\b",
   "v": "\\b(?:\\d+|one|two|three|four)\\s*(?:or|to|-|–)\\s*\\d+\\s*(?:pages?|screens?|sections?)\\b",
   "q": "How many pages or screens do you need, and what is each one for?",
   "r": "A 3-page site and a 12-page site are priced and scheduled very differently."
  },
  "features": {
   "l": "Features",
   "w": 5,
   "f": true,
   "q": "What must the product do on day one, and what can wait?",
   "r": "Unlisted features turn into surprise work after the quote."
  },
  "content": {
   "l": "Content & assets",
   "w": 4,
   "c": "\\b(?:you|i|we|client|they)(?:['’]?ll| will| shall| can)?\\s+(?:provide|supply|send|write|handle|prepare|create|share|mail|email)\\b[^.,;!?\\n]*|\\b(?:photos?|pics?|images|copy|content|text|logo|designs?|wireframes?)\\b[^.,;!?\\n]{0,24}\\b(?:provided|supplied|written|handled)\\s+by\\s+(?:us|me|you|client|they)\\b|\\b(?:photos?|pics?|images|copy|content|text|logo)\\b[^.,;!?\\n]{0,20}\\bready\\b[^.,;!?\\n]{0,20}\\b(?:send|share|mail|email)\\b",
   "v": "\\b(?:designs?|mockups?|logos?|photos?|pics?|images|copy|content|text|branding|wireframes?)\\b",
   "sv": true,
   "q": "Who provides the text, images and logo, and by when?",
   "r": "Late or missing content is the most common cause of delay."
  },
  "deadline": {
   "l": "Deadline",
   "w": 5,
   "c": "\\b(?:by|before|due|until)\\s+(?:the\\s+)?(?:next\\s+)?(?:(?:mon|tues?|wed(?:nes)?|thurs?|fri|sat(?:ur)?|sun)(?:day)?\\b|\\d{1,2}(?:st|nd|rd|th)?\\s+(?:of\\s+)?(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\\b|(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\\s+\\d{1,2}\\b|end of (?:the )?(?:week|month|jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\\b)|\\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\\s+\\d{1,2}(?:st|nd|rd|th)?\\b|\\bin\\s+(?:\\d+|a|one|two|three|four|five|six)\\s+(?:days?|weeks?|wks?|months?)\\b|\\bwithin\\s+\\d+\\s+(?:days?|weeks?|wks?|months?)\\b|\\b\\d{1,2}[/.-]\\d{1,2}[/.-]\\d{2,4}\\b|(?<!share them )(?<!share it )(?<!send them )(?<!send it )\\btomorrow\\b|\\bend of (?:the )?(?:week|month|jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\\b",
   "v": "\\b(?:asap|as soon as possible|quickly|quick|super fast|fast|soon|urgent(?:ly)?|immediately|right away|rush(?: job)?|(?:eom|end of (?:the )?(?:week|month)|tomorrow)\\s+or\\s+(?:maybe|perhaps|later|early)[^.,;!?\\n]*)\\b",
   "sv": true,
   "q": "What is the deadline, as a date?",
   "r": "Without a date, “soon” means something different to each side."
  },
  "budget": {
   "l": "Budget",
   "w": 3,
   "c": "[$€£₹~]\\s?\\d[\\d,.]*\\s?k?(?:\\s*[-–]\\s*[$€£₹]?\\s?\\d[\\d,.]*\\s?k?)?|\\b(?:usd|eur|inr|rs\\.?)\\s?\\d[\\d,.]*\\s?k?\\b|\\b\\d[\\d,.]*\\s?k?\\s*(?:usd|eur|inr|rs\\.?|dollars|rupees)\\b|\\b(?:budget|under|max|around|about)\\b[^.,;\\n]{0,20}?\\d[\\d,.]*\\s?k\\b(?!\\s*(?:users?|visitors?|downloads?|customers?|followers?|views?|pages?|items?))",
   "v": "\\b(?:cheap|affordable|low[- ]cost|reasonable|budget[- ]friendly|tight budget|budget (?:is |kinda )?(?:tight|low|limited|small)|no crazy price)\\b",
   "sv": true,
   "q": "What budget range do you have in mind?",
   "r": "Scope that doesn’t fit the budget is found out too late."
  },
  "design": {
   "l": "Look & feel",
   "w": 3,
   "c": "\\b(?:like|similar to|inspired by)\\s+(?:the\\s+)?[\\w-]+\\.[a-z]{2,}\\b|\\b(?:brand colou?rs?|brand palette|colou?r palette|style ?guide|brand guidelines|figma)\\b|#[0-9a-f]{6}\\b",
   "v": "\\b(?:modern|clean|sleek|minimal(?:ist)?|nice|beautiful|professional|attractive|stylish|fresh|cool|simple|elegant|premium|user[- ]friendly|intuitive|polished|eye[- ]catching)\\b|\\b(?:like|similar to|inspired by)\\s+(?!a\\b|an\\b|the\\b|this\\b|that\\b)[\\w-]+",
   "q": "Do you have brand colours, a logo or example sites we should follow?",
   "r": "Taste can’t be inferred, and redesign rounds are costly."
  },
  "platform": {
   "l": "Platform / tech",
   "w": 3,
   "c": "\\b(?:wordpress|shopify|wix|squarespace|webflow|react|next\\.?js|vue|angular|laravel|django|flutter|react native|html|ios|android|mobile app|web ?app|woocommerce)\\b",
   "q": "Is there a platform or tech stack you need, or may I choose?",
   "r": "The platform decides cost, hosting and who can edit the site later."
  },
  "audience": {
   "l": "Audience",
   "w": 3,
   "c": "\\b(?:for|target(?:ing)?|aimed at|audience(?: is)?)\\s+(?:our |my |the |local |young |small )?(?:customers|clients|students|users|visitors|patients|parents|families|members|shoppers|developers|businesses|tourists|teachers|volunteers)\\b[^.;\\n]*|\\b(?:volunteers|members|customers|clients|students|patients|parents)\\b[^.;\\n]{0,20}\\bwill use it\\b",
   "q": "Who will use it, and what should they be able to do?",
   "r": "Design and features should follow the real user."
  },
  "done": {
   "l": "Definition of done",
   "w": 4,
   "c": "\\b(?:done when|complete when|accepted when|acceptance criteria|sign[- ]?off|definition of done|success (?:means|is))\\b[^.;\\n]*",
   "q": "What must be true for you to call this finished and accepted?",
   "r": "Without it, “finished” can be argued forever."
  },
  "revisions": {
   "l": "Revisions",
   "w": 2,
   "c": "\\b(?:\\d+|one|two|three|four|unlimited)\\s+(?:rounds? of\\s+)?(?:revisions?|edits?|rounds?)\\b",
   "q": "How many rounds of revisions are included?",
   "r": "Open-ended changes quietly erase the margin."
  },
  "hosting": {
   "l": "Hosting & domain",
   "w": 2,
   "c": "\\b(?:i|we|you|client)(?:['’]?ll| will)?\\s+(?:already\\s+)?(?:have|own|got|will buy|will provide|buy|provide|deploy on)\\s+(?:a |the |our |my )?(?:own\\s+)?(?:domain|hosting)(?:\\s+sorted)?\\b[^.;\\n]*|\\balready\\s+(?:have|own)\\s+(?:a |the |our |my )?(?:domain|hosting)\\b|\\b(?:domain|hosting)\\s+(?:is\\s+)?(?:already\\s+)?(?:bought|owned|sorted|handled|set ?up)(?:\\s+by\\s+(?:us|me|client))?\\b",
   "v": "\\b(?:hosting|domain|deploy(?:ed|ment)?)\\b",
   "sv": true,
   "q": "Who provides and pays for the domain and hosting?",
   "r": "Launch day stalls if nobody owns this."
  },
  "payment": {
   "l": "Payment terms",
   "w": 2,
   "c": "\\b(?:\\d+\\s?%|half)\\s*(?:upfront|advance|deposit)|\\b(?:upfront|deposit|milestones?|hourly|fixed[- ]price)\\b",
   "q": "How and when will payment be made (deposit, milestones)?",
   "r": "Agreeing terms first avoids awkward chasing later."
  },
  "other": {
   "l": "Other unclear wording",
   "w": 1
  }
 },
 "FE": [
  [
   "login|sign[- ]?up|user accounts?|authentication",
   "User accounts"
  ],
  [
   "payments?|checkout|stripe(?!\\.[a-z]{2,})|paypal|cart|online store|e-?commerce|online order(?:ing|s)?",
   "Payments / ordering"
  ],
  [
   "booking|appointments?|reservations?|scheduling",
   "Booking"
  ],
  [
   "blog|news section",
   "Blog"
  ],
  [
   "contact form|contact us|enquiry form",
   "Contact form"
  ],
  [
   "cms|admin (?:panel|dashboard)",
   "Admin / CMS"
  ],
  [
   "search",
   "Search"
  ],
  [
   "dashboard|analytics",
   "Dashboard"
  ],
  [
   "multi[- ]?lingual|translations?",
   "Multiple languages"
  ],
  [
   "newsletter|mailing list",
   "Newsletter signup"
  ],
  [
   "seo",
   "SEO"
  ],
  [
   "gallery|portfolio",
   "Gallery / portfolio"
  ],
  [
   "live chat|chatbot",
   "Chat"
  ],
  [
   "animations?",
   "Animations"
  ],
  [
   "responsive|mobile[- ]friendly",
   "Responsive layout"
  ],
  [
   "menu",
   "Menu page"
  ]
 ],
 "H": [
  {
   "d": "scope",
   "s": "unclear",
   "re": "\\b(?:do\\s*[- ]?teen|ek\\s*[- ]?do|thoda\\s+bahut|kuch)\\s+(?:pages?|screens?)\\b",
   "hq": true
  },
  {
   "d": "scope",
   "s": "confirmed",
   "re": "\\b(?:ek|do|teen|chaar|char|paanch|panch|chhe|saat|aath)\\s+(?:pages?|screens?|landing\\s+page)\\b",
   "hq": false
  },
  {
   "d": "content",
   "s": "confirmed",
   "re": "\\b(?:photos?|pics?|logo|content|copy|text|images?)\\b[^.;\\n]{0,24}\\b(?:main|mein|hum|client)?\\s*(?:bhej\\s+dunga|bhejunga|bhej\\s+denge|denge|dunga|share\\s+kar\\s+dunga|likh\\s+dena)\\b",
   "hq": false
  },
  {
   "d": "deadline",
   "s": "confirmed",
   "re": "\\b(?:(?:next|this)\\s+(?:week|month|mon|tues?|wed(?:nes)?|thurs?|fri|sat(?:ur)?|sun(?:day)?)|kal|parso|aaj|mahine ke end|(?:is\\s+)?month\\s+end|(?:\\d{1,2}(?:st|nd|rd|th)?\\s+)?(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)(?:\\s+\\d{1,2})?|(?:\\d+|a|one|two|three|four|five|six|ek|do|teen)\\s+(?:days?|weeks?|wks?|months?|din|haft[ea]))\\s+tak\\b|\\b(?:\\d+|ek|do|teen|chaar)\\s+(?:days?|weeks?|wks?|months?|din|haft[ea])\\s+ke\\s+andar\\b",
   "hq": false
  },
  {
   "d": "deadline",
   "s": "unclear",
   "re": "\\b(?:asap\\s+bhai|thoda\\s+(?:jaldi|fast|urgent)|jaldi(?:\\s+se|\\s+hi)?|fatafat|turant|abhi\\s+ke\\s+abhi|jitna\\s+jaldi)\\b",
   "hq": false
  },
  {
   "d": "budget",
   "s": "confirmed",
   "re": "\\b\\d[\\d,.]*\\s?k(?:\\s*[-–]\\s*\\d[\\d,.]*\\s?k)?\\s*(?:ke\\s+(?:around|aaspas|beech|andar)|tak|fixed|budget)\\b|\\b\\d[\\d,.]*\\s?(?:hazaar|hazar|lakh|lac)\\b|\\bbudget\\s+(?:around\\s+)?\\d[\\d,.]*\\s?k(?:\\s*[-–]\\s*\\d[\\d,.]*\\s?k)?\\b",
   "hq": false
  },
  {
   "d": "budget",
   "s": "unclear",
   "re": "\\b(?:budget\\s+(?:kam|tight|low|limited|chhota)\\s*(?:hai)?|kam\\s+budget|sasta|zyada\\s+(?:mehenga|mahanga|kharcha)\\s*(?:mat|nahi|na)?|bina\\s+zyada\\s+kharche)\\b",
   "hq": false
  },
  {
   "d": "design",
   "s": "confirmed",
   "re": "\\b[\\w-]+\\.[a-z]{2,}\\s+(?:jaisa|jaise|type|ki\\s+tarah)\\b",
   "hq": false
  },
  {
   "d": "design",
   "s": "unclear",
   "re": "\\b(?:kuch\\s+aisa|mast|badhiya|accha|achha|sundar|badiya|attractive\\s+sa|simple\\s+sa|clean\\s+sa)\\b|\\b[\\w-]+\\s+jaisa\\b",
   "hq": false
  },
  {
   "d": "audience",
   "s": "confirmed",
   "re": "\\b(?:customers|clients|students|users|patients|parents|members|shoppers|ladies|bachhon|teachers|tourists)\\s+(?:ke\\s+liye|k\\s+liye)\\b",
   "hq": false
  },
  {
   "d": "revisions",
   "s": "confirmed",
   "re": "\\b\\d+\\s*(?:baar|bar|rounds?)\\s+(?:changes?|edits?|revisions?)\\b",
   "hq": false
  },
  {
   "d": "hosting",
   "s": "confirmed",
   "re": "\\b(?:domain|hosting)\\s+(?:mere|hamare|apne|client\\s+ke)\\s+paas\\s+(?:hai|h)\\b",
   "hq": false
  },
  {
   "d": "payment",
   "s": "confirmed",
   "re": "\\b(?:half|aadha|adha|\\d+\\s?%)\\s+(?:advance|upfront)(?:\\s+de\\s+dunga)?\\b|\\badvance\\s+de\\s+dunga\\b",
   "hq": false
  },
  {
   "d": "other",
   "s": "unclear",
   "re": "\\b(?:wagaira|vagaira|waghera|baad\\s+mein|thoda|kuch|dekh\\s+lena|dekhte\\s+hain|etc\\s+wagaira)\\b",
   "hq": false
  }
 ],
 "VO": "\\b(?:etc\\b\\.?|(?:and so on|a few|some|several|many|a lot of|stuff|things|maybe|probably|somehow|whatever|later|somewhere)\\b)",
 "PT": "\\b(?:web ?site|landing page|web app|mobile app|app|online store|portfolio|logo|dashboard|e-?commerce|blog|game|chatbot|plugin)\\b"
};
if(typeof module!=='undefined')module.exports=PAT;
