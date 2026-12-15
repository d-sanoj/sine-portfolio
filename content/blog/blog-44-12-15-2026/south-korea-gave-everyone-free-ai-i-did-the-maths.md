---
title: "South Korea just gave everyone free AI. I did the maths on what it costs."
slug: south-korea-gave-everyone-free-ai-i-did-the-maths
date: 2026-12-15
description: "South Korea switched on free AI agents for every citizen today, by phone, text, messenger and TV. I did the maths on the reported budget: about $3.70 per citizen per year."
tags: [ai, south-korea, public-service, agents]
cover: img/cover.png
coverAlt: "Title card reading: South Korea just gave everyone free AI. Three AI agents, free for every citizen, by phone, text, messenger and TV. Stats: 51 million citizens covered; 250 billion won next year's budget, about $189 million; $3.70 per citizen per year. Launched 15 December 2026, free at least until 2030, the government says."
---

![Title card reading: South Korea just gave everyone free AI. Three AI agents, free for every citizen, by phone, text, messenger and TV. Stats: 51 million citizens covered; 250 billion won next year's budget, about $189 million; $3.70 per citizen per year. Launched 15 December 2026, free at least until 2030, the government says.](img/cover.png)

At 10 a.m. in South Korea on December 15, 2026, the country switched on free AI for every citizen. The president called it a bold undertaking unprecedented anywhere in the world, and Reuters quoted experts saying the nationwide scope and domestic-model focus appeared unique. Not a free trial. Not a discount. Three AI agents, paid for by the government, that anyone in the country can use without paying.

An AI agent is software that does not just answer questions, it also does tasks for you, like booking a train ticket or getting a government document. That is the difference here. These agents are connected to government systems, so they can act, with your approval, instead of only chatting.

I read the launch reporting from Yonhap, Reuters and Korean outlets, then did my own maths on the question nobody puts in the headline: what does free AI for a whole country actually cost? The script and numbers are downloads at the end: [korea_ai_maths.py](korea_ai_maths.py) and [results.json](results.json).

## What launched today

The programme is called "AI for All", led by the Ministry of Science and ICT, South Korea's science and technology ministry. Three groups of companies built it, each led by a company that already has a way to reach people.

SK Telecom, a mobile phone carrier, runs a service called A.ll. You reach it by calling or texting a phone number, 1532-1000. No app to install. KT, the other big carrier, runs eeumcube, which you reach by calling 100, through a TV, or through an app; it connects specialist agents for seven areas of daily life, including real estate, finance, education and welfare. Kakao runs Dr.TalkTalk inside KakaoTalk, the country's most widely used messenger app, so there is nothing new to download there either.

![Diagram titled No app needed. Three cards: A.ll from SK Telecom, call or text 1532-1000; eeumcube from KT, call 100, TV, or app; Dr.TalkTalk from Kakao, inside KakaoTalk. Caption: Book trains, get government documents, check benefits — with your approval.](img/channels.png)

That choice of channels is the smartest part of the design. An elderly person who has never installed an app can still call a number and talk. A person who lives in KakaoTalk never leaves it. A family can use the TV. The AI meets people where they already are, instead of asking everyone to learn a new app.

What can the agents do? Reporting from the launch lists booking KTX high-speed train tickets, issuing government certificates, checking which public benefits you qualify for and helping you apply, reserving public facilities, and everyday briefings. SK Telecom's agent can also make phone calls and reservations on your behalf, after you approve the task. Reports differ on exactly which service handles which document, so check the official site, ai4all.go.kr, before relying on a specific one.

The models behind the agents are Korean. Kakao's service uses Kakao's Kanana model together with LG AI Research's EXAONE. SK Telecom uses its own Korean model family. The rules require most use to run on Korean models: at least half on a domestic foundation model, meaning a large AI model built in South Korea, and at least 30 percent on models from other Korean companies. Limited use of foreign models is allowed, but the government does not fund that part. That is a deliberate choice: the country wants its own AI models and services, not only rented American ones.

## The maths: what free costs

Free for citizens is not free to run. AI runs on special computer chips called GPUs, and renting them is the biggest cost. The government plans to spend 250 billion won next year on the programme. Yonhap converts that to about $188.98 million. The won is South Korea's currency.

Here is where that money goes, from the National Assembly budget analysis reported in Korean media: about 170 billion won rents GPU chips and computing power, 30 billion won runs and improves the three services (10 billion to each group), and 50 billion won builds more specialist agents for daily life.

![Bar chart titled Where the 250 billion won goes. Renting GPU chips to run the AI: 170 billion won, 68 percent. Building more specialist agents: 50 billion won, 20 percent. Running the three services: 30 billion won, 12 percent. Caption: Most of the money is not the apps. It is the computers the AI runs on.](img/budget.png)

Now divide. South Korea has about 51 million people; the government figure reported by Reuters is 51.06 million. 250 billion won spread over 51.06 million citizens is about 4,896 won per person per year, roughly $3.70. This is next year's reported service budget, not every won the wider programme will ever spend. That is the cost of giving every single citizen access, whether they use it or not.

Of course, not everyone will use it daily. Korean reporting says the budget was calculated assuming 10 million people might use the service each day. At that level, the maths is 25,000 won per daily user per year, about $1.57 per month. Compare that with a paid AI subscription like ChatGPT Plus at about $20 a month. That is roughly one-thirteenth of the subscription price. This is not a like-for-like price: $1.57 is next year's whole reported budget spread over an assumed 10 million daily users, while $20 is the retail price one person pays for ChatGPT Plus. The two numbers buy different things, so treat the gap as scale, not proof of efficiency.

![Bar chart titled What free AI costs per person. Per citizen, per year: $3.63. Per daily user, per month: $1.57, if 10 million people use it daily, the planning assumption reported for the budget. ChatGPT Plus, per month: $20.](img/cost.png)

The GPU part is worth picturing. For next year, reports put the planned rented computing at about 2,000 Nvidia B200 chips; the launch services began with 512 government-supplied B200s this year. If 10 million people used the service daily, that would be about 5,000 assumed daily users per planned chip, a planning ratio, not a measured capacity. Spreading the whole 170 billion won computing budget over 2,000 planned chips gives about 85 million won of computing budget per chip per year, which is not necessarily the rental price of one chip. When people say AI is expensive, this is what they mean: the chips, not the software.

Each of the three groups is aiming for 5 million monthly active users by the end of 2026, and Kakao has said it aims for 10 million by the end of 2027. The government says general chat and government-linked services will stay free with no usage limits at least until 2030; the concrete figure reported so far is next year's 250 billion won. Some specialist services, like health counselling and education assistants, may charge money later, the ministry has said.

## How good is it?

This is where you should read carefully, because two different numbers are being quoted.

The companies say, from their own internal tests, that the services perform at around 90 percent of global free AI services. The science minister told a cabinet meeting the service had reached almost 90 percent of the performance of paid foreign AI, without naming the comparison services or the criteria, Reuters reported. Those are the builders grading their own work.

Reuters added an outside reference point: on Artificial Analysis' intelligence index, a public ranking of AI models, the underlying Korean models behind the service, not the complete phone and messenger services, score between 8 and 11, against 65 for the top-ranked Anthropic model. That does not mean the service is useless. A model that books your train ticket and gets your certificate correctly does not need to be the smartest model in the world. It needs to be right about your task, in Korean, inside the systems it is connected to. But it does mean "90 percent" and the independent ranking are measuring different things, and only one of them was measured by someone else.

Launch day also had the usual first-day problems. Korean reporting says eeumcube failed to answer some requests about 20 minutes after opening, blaming heavy traffic, Dr.TalkTalk paused its search feature for a while to avoid a crash, and A.ll had access problems later that morning. A public trial group runs alongside the launch from December 15 to 30 to collect feedback on accuracy, unfair answers and safety. In other words, today is the real beginning, not the finished product.

## Why this matters

South Korea is already among the largest markets for paid AI, Reuters reported. Separately, WiseApp Retail counted about 24.7 million monthly active users of ChatGPT's mobile app in September, nearly half the population. So this is not a country discovering AI. It is a country deciding that AI access should be public infrastructure, like roads or broadband, and that the models should be its own.

That decision has a simple logic. If AI agents become how people book, apply, pay and get documents, then people without money for subscriptions get locked out of daily life. Putting the agent on a phone number, a messenger and a TV, free, is an attempt to stop that gap before it opens. The president called it, in Korea Herald reporting, "a bold undertaking unprecedented anywhere in the world". Other governments will watch whether it works.

There are open questions the launch does not answer. How accurate are the agents on real government tasks, where a wrong answer has consequences? What happens to the data citizens share with a state-backed agent? Will people choose a free domestic agent over the foreign AI they already pay for? And can a fixed yearly budget keep up if usage grows past the plan? The trial period is meant to surface exactly these things.

## The bottom line

Today a whole country got free AI agents that answer by phone, text, messenger and TV, and can do real tasks in government systems. The reported cost is about $189 million next year, roughly $3.70 per citizen. Whether the quality is good enough is still an open question, and the honest numbers to watch are the trial results and how many people actually use it.

But the idea itself is the breakthrough: AI treated as something a country provides to everyone, not something only subscribers get. If it works in South Korea, expect copies.

Downloads: [korea_ai_maths.py](korea_ai_maths.py) (the maths in this post) and [results.json](results.json) (the numbers it produces).

Sources: Yonhap via Korea JoongAng Daily, "Korea launches free AI agents nationwide", December 15, 2026; Reuters, "South Korea to launch free homegrown AI service taking on foreign rivals", December 14, 2026; Korea Herald and Korea Times launch reporting, December 14–15, 2026; National Assembly Budget Office analysis as reported in Korean media, December 1, 2026.
