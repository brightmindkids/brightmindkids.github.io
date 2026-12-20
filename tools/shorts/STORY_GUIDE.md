# Daily manners Short: how to write the story

Audience: children aged 2 to 8 and their parents, English. One gentle, 45 to 60 second story a day that
teaches ONE good manner. Recurring family: Sami (boy, 7), Lina (his sister, 5), Jad (little brother, 3),
Mama (wears a teal headscarf), Baba, Teta (grandma), Omar (Sami's friend), Ms. Sara (teacher).

## The shape (follows the yt-script skill: the first seconds are the whole job)

1. **Hook, scene 1, first line.** A question or a tiny problem that a child recognises, then the
   characters. The on-screen `title` (max 48 characters) is the hook text, e.g. "Oops! Sami knocked down
   Lina's tower". No channel intro, no "hello friends", no subscribe line.
2. **The problem** (1-2 scenes): someone forgets the manner, or feels sad because of it.
3. **The turn** (1 scene): a character stops and thinks, often "How would I feel?".
4. **The right way** (1-2 scenes): the character uses the manner, in simple words children can copy.
5. **The happy ending** (last scene, `"sparkle": true`): everyone happy, plus ONE short narrator line
   with the lesson.
6. The end card is automatic: "Say it with me!" plus the 1 to 3 `chant` phrases (the exact words a child
   can say, e.g. "Please", "Thank you", "Excuse me", "Can I play too?"), then "See you tomorrow".

## Rules

- 5 to 7 scenes, 100 to 130 spoken words in total (the renderer refuses fewer than 90 or more than 140).
- Short sentences, everyday words, at most about 20 words per line. Dialogue lines are what a child
  would really say.
- Kind and warm: nobody is mocked, punished harshly or called bad. No scary or violent content, no
  brands, no screens or phones as the solution, no real people, no famous characters.
- Universal family values. Religious practice is not the topic; a Ramadan or Eid setting is fine on those
  dates, without teaching religious rules.
- Never repeat a manner + situation already in `log.json`. Rotate through the topic list below.
- Choose backgrounds, characters, expressions, poses and props ONLY from the lists below; the renderer
  validates every id.
- Place characters with `x` between 0.2 and 0.8 (centres), at most 3 per scene, facing each other: the
  character on the right gets `"flip": true`. Props: `x` 0.15-0.85, `y` 0.74-0.80 (on the floor).

## Kit (exact ids)

- Backgrounds: home, kitchen, bedroom (night), classroom, park, garden, street (shop), bus
- Characters: sami, lina, jad, omar, mama, baba, teta, ms_sara
- Expressions: happy, big_smile, sad, cry, surprised, upset, thinking, shy, proud
- Poses: down, wave, open, point, hold, hug, hands_up, cover (hands over mouth)
- Props: ball, book, cookies, gift, toy_car, teddy, cup, flowers, backpack, apple, blocks, crayons,
  broken_toy, trash, heart, star, plate, sandwich
- Speakers (`who`): narrator, or a character id. Narrator lines carry most of the story.

## Topics to rotate (one manner per video)

please, thank you, sorry, excuse me, sharing, taking turns, waiting your turn, asking before taking,
greeting people (hello, good morning), saying goodbye, table manners, chewing with mouth closed,
listening when someone talks, not interrupting, helping at home, tidying up toys, gentle hands,
inside voice, kindness to a new friend, including others in games, helping someone who fell,
respecting elders, giving your seat, washing hands, covering a sneeze or cough, being honest,
apologising and fixing it, being a good sport (losing kindly), patience, saying "I love you",
caring for plants and animals, not littering, knocking before entering, accepting "no" calmly,
comforting a sad friend, gratitude for food, being gentle with younger siblings.

## The JSON (save as story.json; see render.py for the full schema)

```json
{
 "slug": "kebab-case-unique",
 "title": "on-screen hook, max 48 characters",
 "manner": "Saying sorry",
 "scenes": [
  {"bg": "home",
   "chars": [{"id": "sami", "x": 0.3, "expr": "happy", "pose": "wave"},
             {"id": "lina", "x": 0.7, "expr": "shy", "pose": "down", "flip": true}],
   "props": [{"id": "blocks", "x": 0.5, "y": 0.77, "scale": 1.2}],
   "lines": [{"who": "narrator", "text": "..."}, {"who": "lina", "text": "..."}]}
 ],
 "chant": ["I'm sorry", "Can I help?"],
 "youtube": {
  "title": "Sami Says Sorry | Good Manners Story for Kids #shorts",
  "description": "2-3 sentence summary for parents.\n\nSay it with Sami: \"...\"\n\nA new kindness story every day for kids aged 2 to 8.\nMore stories, printables and books: https://brightmindkids.github.io\n\n#goodmanners #kidsstories #storytime #shorts",
  "tags": ["good manners for kids", "..."]
 }
}
```

YouTube title: max 70 characters, starts with the character and the manner, ends with "#shorts".
Tags: 8 to 12, plain search phrases parents type.
