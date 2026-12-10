# Orientation: switching from Intelligent Technologies to Open Learning (LO1)

**Josip Haznadarević, Fontys ICT, start semester, block 3**

---

## 1. Why there is a second orientation document

In block 2 I chose Intelligent Technologies for semester 2. My technical coach graded that document "beginning" and gave me three points of feedforward:

1. I named mathematics as an important skill for the master's I want after this bachelor, but I missed the Academic Preparation Program, which is the only place at Fontys ICT with serious mathematics.
2. I dismissed Open Learning too quickly.
3. I can look at what other universities offer, in maths or in anything else my master's needs, and fit that into the free study area of S4 or S7.

Since then I have spent a few weeks in the Intelligent Technologies sessions for the HouseMe challenge, looked at Open Learning again, and talked to people about it. I changed my mind. This document explains what I saw in Intelligent Technologies, why I now want Open Learning, and how the maths gets done.

## 2. What hasn't changed: the goal

The goal from my personal leadership document is the same: a master's in computational neuroscience or neurotechnology, and working with signals from the body (EEG, EMG, BCI). Everything below is judged against that.

What did change is how I look at the route. Last time I asked which topic teaches me the most useful things. This time I asked which semester lets me steer towards the goal myself, and which one leaves the most on my record that a master's admission committee can see.

## 3. Intelligent Technologies so far

### 3.1 What we did

In the sessions so far we did basic Arduino work: blinking LEDs, reading a sensor, simple circuits. It moves slowly.

In HouseMe I did more than that on my own, because the project asked for it. I built two of our three ESP32 nodes (common area and entrance) with one shared firmware: BME280 climate sensors, leak sensors, an RC522 RFID reader for the door, a VC0706 camera over UART, a solar panel measured through a voltage divider, and everything publishing over MQTT to the team's broker (`REALIZATION-Josip`). Before that, in challenge 1, I had an ESP32 reading two radar sensors and a PIR sensor over serial.

### 3.2 What that tells me

I still like hardware. Challenge 1 and HouseMe were the parts of this semester I enjoyed most, and that doesn't change.

But the sessions sit far below what I was already doing in my projects. If semester 2 keeps this pace and only steps up a little, I spend a whole semester relearning things I can already do, and I would call that a wasted semester. I can't say yet whether something important is missing from the topic, because we haven't gone past the basics. That uncertainty is part of the problem: I would be betting a full semester on the pace picking up.

The one thing I know I need from hardware, an amplifier front end that can measure a 10 to 50 µV EEG signal (challenge 2 showed the ESP32's ADC steps are about 0.8 mV), is nowhere near the level the sessions are at.

## 4. Open Learning, second look

### 4.1 What it is

From the Fontys ICT study guide (Open Learning pages for semester 2, S3 and S4):

- No fixed curriculum. *"Instead of following a set curriculum, you'll take on real-world projects from industry partners."*
- The main assignments are challenges from companies and organisations, and *"you can pick an existing challenge or even pitch your own."*
- A 140-hour Personal Challenge, and a group challenge.
- Progress goes into a certified portfolio, with *"two personal coaches who check in regularly."* No high-stakes tests.
- At the end you have a competence profile, *"which can even lead to a personalized diploma based on your strengths."*
- *"There's no fixed starting point"*, and afterwards you can continue in Open Learning or move to another Fontys ICT track.
- It runs in semester 2, and in the main phase as Open Learning S3 and S4.

### 4.2 What I learned from talking to people

I got into a conversation with a teacher and asked about Open Learning. He explained it in more detail than the study guide does. I also talked to a few friends who are choosing Open Learning for semester 2 right now. Two things came out of those conversations that I hadn't understood last time:

1. **More than one thing on my bachelor.** In a topic semester my record says one thing: Intelligent Technologies. In Open Learning the competence profile is built from what I actually did, so it can show hardware, signal processing and machine learning side by side. For a neurotechnology master that is exactly the mix I need to show.
2. **I can learn the courses I'm interested in.** Instead of following one topic's programme, I can go after the subjects that move me towards my goal. The study guide doesn't spell out how this works in Eindhoven (it only says that in Tilburg Open Learning runs in combination with other topics), so I will confirm with the Eindhoven contact, Martijn Ruissen, which sessions I can join if I can still join.

### 4.3 Why I dismissed it last time, and why that reason doesn't hold

Last time I wrote that Open Learning fit my goal best, and that I didn't choose it because I was scared of my own procrastination. My coach was right that this was too quick.

Thinking about it again, I don't think the fear holds. Whatever I'm working on, I meet my deadlines. Open Learning has deadlines too: the challenges, the Personal Challenge, the portfolio, and two coaches checking in. That is enough structure for me. I would rather take the semester that fits the goal and deal with planning myself than take a safer one I already outgrew.

The other reason I gave last time was that I needed someone to teach me the hardware basics properly first. After this block I don't think that's true any more. The basics are what the sessions are covering now, and I already did them in my projects.

### 4.4 How I would use it

I'll see what projects are on offer and pick the ones that point towards neuro. Where there is no such project, I can pitch my own. My parked idea from block 2, an EMG game controller, would work well for a challenge or the Personal Challenge: it measures muscle signals, which are much stronger than EEG and easier to start with, and it needs both the hardware half (a measuring front end) and the software half (decoding) of a BCI.

## 5. Comparing again

Same criteria and scale as last time (1 = poor fit, 5 = strong fit). Last time I couldn't score Open Learning, because how well it fits depends on what I make of it. Now that I know what I would do with it, I can.

| Criterion                                   | Intelligent Technologies (block 2 score) | Intelligent Technologies (now) | Open Learning (now) |
| ------------------------------------------- | ---------------------------------------- | ------------------------------ | ------------------- |
| 1. Brings me closer to body signals         | 3                                        | 2                              | 4                   |
| 2. Builds skills a neuro master's looks for | 4                                        | 3                              | 4                   |
| 3. I enjoyed the related work               | 4                                        | 4                              | 4                   |
| 4. Keeps doors open                         | 4                                        | 3                              | 5                   |
| **Total**                             | **15**                             | **12**                   | **17**        |

Intelligent Technologies dropped on criteria 1, 2 and 4 because of the pace: what I've seen so far doesn't get close to biosignal hardware, and a semester spent on basics doesn't add anything to my record. Open Learning scores high on 1 and 2 only if I pick the right projects. That is on me, and I'm fine with that.

## 6. My decision

**I want to switch from Intelligent Technologies to Open Learning, as soon as possible.**  Ideally that means changing my semester 2 choice now and starting to follow Open Learning before semester 2 begins.

What I give up is the structured hardware programme. The part of it I really need (electronics for measuring biosignals) is far ahead of where the sessions are now, and I can work towards it through my own challenges in Open Learning, and later through the Minor Signals & Embedded Systems in S7 (section 7.2).

## 7. The mathematics

### 7.1 The Academic Preparation Program

I looked into it after the feedback. From what Fontys publishes, Academic Preparation is a specialisation for students who want a master's. It prepares for a pre-master at TU/e or JADS, or for the Master of Applied IT at Fontys, and it includes a fast-lane maths course meant to show whether you can handle university-level applied mathematics. It is in the later part of the bachelor, not semester 2, so it doesn't affect the choice I'm making now. I'll check with my coach which semester it runs in this year and whether I can take it from Open Learning.

There is one thing my own research on masters adds. The two Dutch research masters closest to my goal, Radboud Cognitive Neuroscience and Maastricht, exclude HBO graduates in writing, even with a pre-master. Most of the programmes on my shortlist are abroad (TU Graz, Aalto, Tübingen, Trento). They don't ask for a pre-master. They count how many ECTS of maths are on my transcript, and in which subjects: calculus, linear algebra, probability and statistics. So Academic Preparation is useful, but on its own it doesn't solve my problem. Maths credits on paper do.

### 7.2 The maths and neuro plan

| When                   | What                                                              | Why                                                                                                                                                                                                              |
| ---------------------- | ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| S4 (free study area)   | **TU/e 2DL00 Basic Mathematics** (calculus)                 | Calculus is the credit an HBO-ICT profile most often lacks. It counts for BCCN Berlin's analysis requirement and the Radboud AI pre-master maths certificate. Around €100, evening classes, starts in February. |
| S4                     | **Foundations of Computer Science**                         | Linear algebra and probability & statistics with real exams, plus logic, automata and algorithms. That's exactly what a transcript check counts.                                                                 |
| July, at the end of S4 | **Neuromatch Academy, Computational Neuroscience** (online) | A three-week intensive course in computational neuroscience. It runs once a year: 5 to 23 July in 2027, applications open in February.                                                                           |
| S5                     | **Internship** in a neuro setting                           | Examples I've found: Kempenhaeghe epilepsy centre (already works with Fontys), imec / Holst Centre in Eindhoven (EEG wearables), clinical physics groups in hospitals, TU/e and Donders labs, BCI startups.      |
| S7                     | **Minor Signals & Embedded Systems**                        | Signal characteristics, conversion and processing, embedded control. This is the signal processing that challenge 2 showed I need.                                                                               |
| S8                     | **Graduation project** on EEG or neural decoding            | The one piece of evidence that says "neuro" on a CV that otherwise says ICT.                                                                                                                                     |

Next to this I'm keeping an ECTS mapping table: one row per module, showing which category it counts for (calculus, linear algebra, statistics, programming, signal processing), so I can show admission committees exactly what I have. I'll ask my coach to countersign it once it's filled in, since currently its empty.

### 7.3 Answer to the feedforward

| Feedforward                                                       | What I did                                                                                                                                                                                                                                                           |
| ----------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Missed the Academic Preparation Program                           | Looked into it (7.1). It is in the later semesters, so it doesn't change my semester 2 choice. I'll check whether I can take it alongside Open Learning, but my main maths route is the plan in 7.2, because my target masters look at maths ECTS on the transcript. |
| Dismissed Open Learning too quickly                               | Took a second look, talked to a teacher and to students choosing it, and changed my choice to Open Learning (sections 4 and 6).                                                                                                                                      |
| Options at other universities, in the free study area of S4 or S7 | TU/e 2DL00 calculus in S4, Neuromatch Academy online, the Minor Signals & Embedded Systems in S7, and a neuro internship in S5 (7.2).                                                                                                                                |

## 8. Next steps

1. Talk to my student coach about switching to Open Learning, and about the earliest moment I can do it.
2. Contact Martijn Ruissen (Open Learning, Eindhoven) about starting, and about which sessions from other topics I can join.
3. Check which semester Academic Preparation runs in, and whether it can be combined with Open Learning.
4. Register for TU/e 2DL00 when registration opens for S4.
5. Apply to Neuromatch Academy when applications open.

## 9. Sources

- Fontys ICT Study Guide, Open Learning: `https://studyguide.fontysict.nl/introduction/x-open-learning`, `https://studyguide.fontysict.nl/main/open-learning-s3/`, `https://studyguide.fontysict.nl/main/open-learning-s4/`, and the main phase overview `https://studyguide.fontysict.nl/main/`.
- Fontys ICT Eindhoven, Academic preparation specialisation and the Accelerated Bachelor ICT & Software Engineering pages on fontys.nl. The academic preparation page has since moved, so its content comes from the programme overview and older Fontys ICT programme guides.
- Neuromatch Academy, Computational Neuroscience: `https://neuromatch.io/computational-neuroscience/`.
- Conversations with a Fontys ICT teacher and with fellow students choosing Open Learning for semester 2.
- Technical coach feedback on my block 2 orientation, 10 November.
