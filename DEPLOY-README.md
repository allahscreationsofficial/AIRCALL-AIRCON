# AIRCALL Aircon — ওয়েবসাইট

সিঙ্গাপুরের এয়ারকন সার্ভিসিং ও লেজ নেটিং ব্যবসা **AIRCALL Aircon**-এর সম্পূর্ণ স্ট্যাটিক ওয়েবসাইট। Cloudflare Pages-এ ফ্রি হোস্টিংয়ের জন্য তৈরি। ডোমেইন: `aircall.com.sg`, ইমেইল: `care@aircall.com.sg`।

## গঠন

- `site-config.json` — কেন্দ্রীয় কনফিগ: ব্যবসার তথ্য, দাম, ব্র্যান্ড, রিভিউ। **TODO লেখা জায়গাগুলোতে আসল তথ্য বসাতে হবে** (WhatsApp নম্বর, ফোন, ঠিকানা, খোলার সময়, UEN, সোশ্যাল লিংক, ম্যাপ)।
- `content/` — সার্ভিস, ব্লগ আর্টিকেল, এলাকা ও পলিসির লেখা (JSON)।
- `src/build.py` — জেনারেটর স্ক্রিপ্ট; `src/style.css`, `src/app.js` — ডিজাইন ও ইন্টার‌্যাকশন।
- `dist/` — তৈরি ওয়েবসাইট (এটাই Cloudflare Pages-এ আপলোড হবে)।

## আবার তৈরি করা

কনফিগ বা কনটেন্ট বদলানোর পর:

```bash
cd ~/workspace/projects/aircall-aircon
python3 src/build.py
```

## প্রকাশের আগে অবশ্যই পূরণ করতে হবে (TODO)

`site-config.json`-এ যেগুলো এখনো TODO আছে:

1. `whatsapp_number_e164` — দেশের কোডসহ WhatsApp নম্বর (শুধু সংখ্যা, যেমন `6581234567`)। এটি না বসালে Book Now বাটন Contact পেজে যাবে।
2. `phone_display` — সাইটে দেখানো ফোন নম্বর।
3. `address`, `opening_hours` — অফিসের ঠিকানা ও খোলার সময়।
4. `legal_name`, `uen` — রেজিস্টার্ড কোম্পানির নাম ও UEN।
5. `social` — Facebook / Instagram / TikTok লিংক (না থাকলে TODO রেখে দিলে ফুটারে দেখাবে না)।
6. `google_map_embed_url` — Google Maps embed লিংক (না দিলে কভারেজের তথ্য দেখাবে)।
7. `reviews` — আসল Google রিভিউ পেলে যোগ করুন; ভুয়া রিভিউ বসাবেন না।
8. ওয়ারেন্টির মেয়াদ — `content/locations-policies.json`-এর warranty অংশে `[TODO: confirm warranty period]` আছে, নিশ্চিত করে বসাতে হবে।
9. লেজ ওয়াশের দাম — এখন $180/unit ধরা আছে (`pricing.ledge_wash_per_unit`); ক্লায়েন্ট অন্য দাম বললে এখানেই বদলান, পুরো সাইটে আপডেট হবে।

## Cloudflare Pages-এ প্রকাশ (ফ্রি)

1. [dash.cloudflare.com](https://dash.cloudflare.com)-এ লগইন করে **Workers & Pages → Create → Pages → Upload assets** বেছে নিন।
2. প্রজেক্টের নাম দিন (যেমন `aircall-aircon`)।
3. `dist/` ফোল্ডারের **ভেতরের সব ফাইল** আপলোড করুন (ZIP আপলোড করলেও Cloudflare নিজে খুলে নেয়)।
4. Deploy করুন — `প্রজেক্টের-নাম.pages.dev` ঠিকানায় সাইট লাইভ হবে।
5. পরে আপডেট করতে একই প্রজেক্টে **Create new deployment** দিয়ে নতুন `dist/` আপলোড করুন।

## Namecheap থেকে ডোমেইন সংযোগ

1. Cloudflare Pages প্রজেক্টে **Custom domains → Set up a custom domain**-এ `aircall.com.sg` যোগ করুন।
2. Cloudflare ডোমেইনটি নিজের DNS-এ নিতে বলবে: Cloudflare-এ সাইট হিসেবে ডোমেইন যোগ করলে দুটি nameserver দেবে।
3. Namecheap-এ লগইন করে **Domain List → aircall.com.sg → Manage → Nameservers**-এ **Custom DNS** বেছে Cloudflare-এর দেওয়া দুটি nameserver বসান।
4. DNS ছড়াতে কিছু ঘণ্টা লাগতে পারে; এরপর Cloudflare নিজে থেকেই HTTPS (SSL) চালু করে দেবে।
5. `www.aircall.com.sg`-ও Custom domains-এ যোগ করে মূল ডোমেইনে redirect করে দিন।

## প্রফেশনাল ইমেইল (care@aircall.com.sg)

- ডোমেইন কিনলেই মেইলবক্স ফ্রি পাওয়া যায় না।
- **ফ্রি পথ:** DNS Cloudflare-এ থাকলে **Cloudflare Email Routing** দিয়ে `care@aircall.com.sg`-এ আসা মেইল Gmail-এ ফরওয়ার্ড করা যায়। তবে উত্তর Gmail ঠিকানা থেকেই যাবে।
- **পূর্ণাঙ্গ মেইলবক্স:** Namecheap Private Email (বা Google Workspace) কিনলে ওই ঠিকানা থেকে মেইল পাঠানোও যাবে। কেনার আগে বর্তমান দাম ও রিনিউয়াল যাচাই করুন।

## নোট

- সব লেখা, ইলাস্ট্রেশন ও লোগো এই প্রকল্পের জন্য নতুন করে তৈরি; কোনো রেফারেন্স সাইটের লেখা/ছবি ব্যবহার করা হয়নি।
- দামগুলো `site-config.json`-এ এক জায়গায় রাখা, যাতে সব পেজে একই দাম থাকে।
