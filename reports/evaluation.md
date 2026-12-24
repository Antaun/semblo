# Evaluation: precision at 5

20 search phrases. Each method's top 5 was marked relevant or not by ear,
without showing the title, genre or which method found it.

| | Semblo (listens to the audio) | Keyword search (genre, tags, title) |
|---|---|---|
| **All phrases** | 82% | 56% |
| mood | 96% | 60% |
| instrument | 76% | 32% |
| tempo | 88% | 56% |
| setting | 68% | 76% |

![Precision at 5](evaluation.png)

## Every phrase

| Phrase | Semblo | Keyword |
|---|---|---|
| sad and lonely music | 100% | 60% |
| happy, cheerful tune | 80% | 80% |
| dark and tense atmosphere | 100% | 80% |
| peaceful and relaxing | 100% | 40% |
| angry, aggressive music | 100% | 40% |
| solo piano | 100% | 0% |
| acoustic guitar | 60% | 60% |
| heavy distorted electric guitar | 100% | 80% |
| violin and strings | 100% | 0% |
| a singer with a soft voice | 20% | 20% |
| slow ballad | 100% | 40% |
| fast, frantic drumming | 100% | 0% |
| upbeat dance beat | 100% | 60% |
| laid-back, slow groove | 80% | 80% |
| driving, steady rhythm | 60% | 100% |
| music for studying late at night | 100% | 60% |
| a party in a club | 80% | 60% |
| a road trip on a sunny day | 80% | 80% |
| background music for a documentary about space | 80% | 100% |
| a quiet coffee shop | 0% | 80% |

## Where Semblo did worse

- driving, steady rhythm
- background music for a documentary about space
- a quiet coffee shop

## Limits

- One person marked everything, and that person built the app.
- Twenty phrases is a small set; a gap of a few points means little.
- Places left empty count as misses: keyword search left 11, Semblo 0.
- Keyword search depends on FMA's tags, which many tracks lack.
