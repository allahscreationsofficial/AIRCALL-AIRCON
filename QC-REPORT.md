# QC-REPORT — AIRCALL Aircon QC Refine (v10, ২০২৬-১২-২২)

তিনটি অডিটের ফলাফলের ভিত্তিতে সব ১৬টি পয়েন্ট বাস্তবায়ন করা হয়েছে।
মূল কমিট: `3bdad7ab41b4e075bef3a8c5c19cd85cdaa89178`
(cache-busting `?v=13`)। পুশ মূল এজেন্ট করবেন।

সীমা মেনে চলা হয়েছে: রেফারেন্সের লেখা/ছবি/রিভিউ/পার্টনার লোগো/ঠিকানা/UEN
কপি করা হয়নি; ক্লায়েন্টের আসল তথ্য (WhatsApp +65 8030 3803, ঠিকানা
202 Marsiling Dr #04-144 Singapore 730202,
AIRCALL AIRCON ENGINEERING PTE. LTD. UEN 202651483K, care@aircall.com.sg,
খোলার সময়) অপরিবর্তিত।

## উচ্চ তীব্রতা — সমাধান

1. **LG লোগো (ব্যবহারকারীর বিশেষ নির্দেশ)** — বৃত্তে শুধু "LG" অক্ষর সরিয়ে
   সরল inline SVG: মেরুন (#a50034) বৃত্তের আউটলাইন, ভেতরে স্টাইল করা
   L-আকৃতির রেখা, G-এর বাঁক ও বিন্দু, পাশে ধূসর "LG" ওয়ার্ডমার্ক।
   বাকি ব্র্যান্ডও পরিমার্জিত: Mitsubishi লাল তিন-হীরা SVG, Daikin ত্রিভুজ,
   Samsung ও EuropAce oval SVG, York নীল ব্যাজ, Hitachi লাল বৃত্ত+H রেখা,
   Midea বৃত্ত-বাঁক, Fujitsu ∞ রেখা; বাকিগুলোর রং/letter-spacing যত্নে।
2. **WhatsApp সবুজ কনট্রাস্ট** — বাটন #22b85c (2.6:1, ফেল) থেকে #0f7a3d
   (সাদা লেখায় 5.42:1, AA পাস), hover #0b6331 (7.39:1)। price/more/perks/
   view-all লিংকও গাঢ় সবুজ #0f7a3d। ভাসমান বাটনও একই রং।
3. **Contact লোগো বিকৃতি** — specificity ঠিক (`img.contact-logo`,
   `footer.site img.foot-logo`, `img.logo-img`): contact 240px প্রস্থ
   অনুপাতসহ, ফুটার 56px, মোবাইল হেডার 40px কার্যকর।
4. **Gallery lightbox অ্যাক্সেসিবিলিটি** — Enter/Space, role=button +
   aria-label, aria-modal, খুললে ফোকাস close বাটনে, বন্ধে ফোকাস ফেরত,
   body scroll-lock, Escape/বাইরে ক্লিক, Tab আটকানো। Before/After
   figure-ও (গ্যালারি + নেটিং পেজ) lightboxে; "+" ব্যাজ সরানো।
5. **_headers ক্যাশ ঝুঁকি** — ছবি/লোগো/favicon/og-image immutable (১ বছর)
   থেকে ৩০ দিন; CSS/JS (?v=13) immutable রাখা; HTML
   `max-age=0, must-revalidate`। Permissions-Policy ও CSP যোগ
   (Google Fonts/Maps embed ও ছোট inline 'js' স্ক্রিপ্ট অনুমোদিত,
   বাকি সব same-origin; object-src 'none', frame-ancestors 'self')।
6. **Schema** — LocalBusiness: @id, legalName, কাঠামোবদ্ধ ঠিকানা
   (street/locality/postalCode/country), openingHoursSpecification
   (Customer Care 24/7; Servicing Mon–Sat 9–6; Installation Mon–Fri 9–6,
   Sat 9–1), sameAs (Facebook/TikTok), image, priceRange।
   Article-এ image/dateModified/mainEntityOfPage/publisher logo।
   FAQ আছে এমন সব পেজে FAQPage schema (মোট ২৯১টি schema ব্লক, সব বৈধ JSON)।
7. **404** — noindex, canonical সরানো, বাটনে cta-row (মোবাইলে margin ভাঙে না)।

## মাঝারি তীব্রতা — সমাধান

8. **scroll-margin-top:74px** সব `[id]`-তে + html scroll-padding
   (ledge-wash অ্যাংকর হেডারের নিচে ঢাকে না)।
9. **Brands/grid3 breakpoint ক্যাসকেড** — media query ক্রম ঠিক করা
   (আগে ≤900-এর নিয়ম ≤680-কে override করত): 561–680px-এ brands
   3 কলাম, grid3 ≤900-এ 2 কলাম ও ≤680-এ 1 কলাম কার্যকর।
10. **ছবির ওজন** — লোগো ছোট সংস্করণ 272px (webp 23KB / png 11KB)
    header/footer/contact-এ; hero-family desktop 443KB→204KB (1440px),
    mobile 214KB→110KB (720px); অব্যবহৃত ৮ ছবি dist থেকে বাদ
    (build এখন শুধু ব্যবহৃত ছবি কপি করে); `img()`-এ আসল width/height
    (images.json থেকে); কার্ড ছবিতে srcset 480/800 (+sizes)।
11. **Netting full-hero portrait ক্রপ** — object-position 50% 68%
    (মোবাইলে 62%), ইউনিট ও নেট ফ্রেমে থাকে।
12. **অ্যাক্সেসিবিলিটি বাকিগুলো** — skip link + main id; ফুটার heading
    h4→h2 (স্টাইল একই); focus outline অস্বচ্ছ #0a6dbe; h2.small-grey গাঢ়
    (#57636e, 6.15:1); burger aria-controls/label বদল/Escape/resize-এ বন্ধ;
    dropdown aria-haspopup/expanded, Escape, hover ফাঁক দূর (top:100%),
    max-height scroll; blog pill aria-pressed, aria-live count,
    reduced-motion-এ scroll auto; টাচ টার্গেট ≥44px
    (প্রধান বাটন/social/burger/pill/pager/nav লিংক)।
13. **হোম collage মোবাইল overlap** — মোবাইলে grid: মূল ছবি পূর্ণ প্রস্থ,
    ছোট ছবি ও stat কার্ড পাশাপাশি, overlap নেই। Contact মানচিত্র
    কলামের ওপরের সঙ্গে সারিবদ্ধ ও পূর্ণ উচ্চতা। Footer columns
    break-inside:avoid। বাইরের সব লিংক (WhatsApp/সোশ্যাল/সোর্স)
    target=_blank rel=noopener noreferrer।

## কনটেন্ট — সমাধান

14. **ওয়ারেন্টি** — Rates-এর প্রতিটি সার্ভিসে মেয়াদ+পরিধি এক লাইন
    (প্যাকেজ, gas, pressure test, netting, ledge wash, condenser,
    installation, repairসহ); warranty পেজে condenser wash ও প্যাকেজ যোগ,
    প্রতিটি লাইনে পরিধি; লোকেশন পেজের বাক্য warranty পেজের দিকে লিংক;
    7-day/90-day/12-month রূপ একরূপ; ভাঙা repair-warranty বাক্য ঠিক।
15. **দামের ভাষা** — টাইটেলে "from" (সার্ভিস ডিটেইল), ledge wash সর্বত্র
    নির্দিষ্ট $150/unit ("starts from" সরানো, হার্ডকোড $150 টোকেনে বদল),
    condenser "$80/unit · $50 add-on", gas টেবিল হেডার "Refrigerant",
    u.p. ব্যাখ্যা (usual price), pressure test-এ "5 or more systems" সারি।
16. **শর্তের স্বচ্ছতা** — Rates-এ নিরপেক্ষ লাইন: "Prices shown are in SGD;
    your final quote is confirmed on WhatsApp before work begins" +
    transport/parking/tax থাকলে confirmed quote-এই উল্লেখ, পরে যোগ নয়;
    surcharge শুধু chemical overhaul-এ 17,000 BTU-এর ওপরে স্পষ্ট।
    প্যাকেজ শর্ত এক অনুচ্ছেদ, validity সংখ্যা অনুমান না করে
    "confirmed at booking"।
17. **দাবি নরম করা** — "Same-Day Slots Subject to Availability" +
    রবিবারে job slot নেই (customer care প্রতিদিন) উল্লেখ;
    HDB netting মূল পেজের ভাষা সতর্ক (ব্লগের সঙ্গে মিলিয়ে: নিয়ম যাচাই,
    লিখিত অনুমতি রাখা); Reviews উপশিরোনাম অবস্থা অনুযায়ী (রিভিউ না
    থাকলে "will appear here as we collect them"), নেভিগেশন অপরিবর্তিত।
18. **ভাঙা বাক্য/ব্যবধান** — "servicing from $50 per unit" ঠিক;
    সার্ভিসিং ব্যবধান সর্বত্র এক বাক্য: "For daily use, service every
    three to four months; for occasional use, about twice a year."
19. **SEO ছোটখাটো** — og:locale en_SG, theme-color, og:image মাপ/alt,
    blog og:type=article + published/modified time, sitemap lastmod
    (আর্টিকেলে প্রকাশের তারিখ), লোকেশন/সার্ভিস টাইটেল ছোট করা।

## নতুন বাইনারি ফাইল

- `assets/logo-small.webp` (272×168, 23KB), `assets/logo-small.png` (11KB)
- কার্ড srcset ভ্যারিয়েন্ট (480/800, মোট ২০টি):
  family-couch, living-room, outdoor-sky, pigeons-balcony, tech-gauges,
  tech-indoors, tech-inspect, wall-ac-room, work-ledge-wash,
  work-netting-after — প্রতিটির `-480.webp` ও `-800.webp`
- পরিবর্তিত (নতুন নয়): hero-family-desktop.webp (204KB),
  hero-family-mobile.webp (110KB)
- dist থেকে বাদ: compressor-workshop, hero-family, hvac-install,
  pcb-repair, tech-closeup, tech-drill, tech-hose, tech-rooftop
  (অব্যবহৃত ৮টি; সোর্স রিপোতে আছে), logo.webp (ছোট সংস্করণ ব্যবহৃত)

## QA ফলাফল (src/qa.py হালনাগাদসহ)

- ১৩৪ পেজ (home 1, service detail 9, location 32+32, blog article 41,
  category 6, core/other 11, 404 1)
- ভাঙা internal লিংক ০; TODO/Coogle পরিচয় ০; লেজ ওয়াশ $150 সর্বত্র
  (২১০ বার, $180 অসঙ্গতি ০, টোকেন লিক ০)
- schema ২৯১ ব্লক, অবৈধ JSON ০; title/meta অনন্য (duplicate ০);
  duplicate id ০; ক্লায়েন্ট তথ্য অপরিবর্তিত যাচাই করা

## বাকি ঝুঁকি / যাচাই বাকি

- **লাইভ ভিজ্যুয়াল যাচাই হয়নি**: ব্র্যান্ড SVG, collage, contact মানচিত্র,
  lightbox ও মোবাইল breakpoint লাইভ ব্রাউজারে দেখা বাকি (এই ধাপে
  ব্রাউজার ব্যবহার হয়নি)। পুশের পর মোবাইল+ডেস্কটপে চোখে দেখা উচিত।
- **_headers ক্যাশ ক্রম**: Cloudflare Pages-এ `/*` HTML নিয়মের ওপর
  নির্দিষ্ট asset নিয়ম override করে কি না লাইভে response header দেখে
  নিশ্চিত করা উচিত। CSP-তে inline স্ক্রিপ্টের জন্য 'unsafe-inline' রাখা
  হয়েছে — চাইলে পরে nonce/hash-এ যাওয়া যায়।
- **GST/transport/package validity**: ক্লায়েন্টের নিশ্চয়তা ছাড়া সংখ্যা
  বসানো হয়নি; নিশ্চয়তা পেলে Rates-এর নিরপেক্ষ লাইন নির্দিষ্ট করা যাবে।
- **আসল রিভিউ/পার্টনার লোগো**: আগের মতোই লিখিত অনুমতি/Google প্রোফাইল
  লিংকের অপেক্ষায়; কাঠামো প্রস্তুত, ভুয়া কিছু বসানো হয়নি।
- **ডোমেইন/ইমেইল**: aircall.com.sg ও care@aircall.com.sg সেটআপ আগের
  অবস্থায়; schema/canonical ওই ডোমেইন ধরেই আছে।
- লম্বা আর্টিকেল টাইটেল (সর্বোচ্চ ৯০ অক্ষর) অর্থ না হারিয়ে ছোট করা কঠিন
  বলে রাখা হয়েছে; লোকেশন/সার্ভিস টাইটেল ছোট করা হয়েছে।

## Publish-ready মতামত

কোড/কনটেন্ট/SEO/অ্যাক্সেসিবিলিটির দিক থেকে publish-ready। পুশের পর
শুধু দুটি লাইভ যাচাই বাকি: (১) মোবাইল+ডেস্কটপে ব্র্যান্ড কার্ড, collage,
lightbox ও contact পেজ চোখে দেখা; (২) response header-এ ক্যাশ নিয়ম ও
CSP ঠিকমতো প্রয়োগ হচ্ছে কি না। কোনোটি ভাঙলে CSS/headers-এর ছোট
সংশোধনেই ঠিক হবে, কনটেন্ট বদল লাগবে না।
