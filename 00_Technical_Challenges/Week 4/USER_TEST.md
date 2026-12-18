# External User Test

## Pocket Wellness Coach — Technical Challenge 4

**Date:** December 12, 2026

**Participant:** External user, anonymized

**Configuration:** Hybrid retrieval with RRF, cross-encoder

reranking, and a final retrieval cutoff of three passages.

## My three key takeaways are that high recall does not necessarily mean high-quality context, architectural complexity must be justified through measurement, and more context is not necessarily better context.

Although additional evaluation is needed to establish generalizability, this challenge demonstrated how systematic evaluation can inform better AI engineering decisions.My three key takeaways are that high recall does not necessarily mean high-quality context, architectural complexity must be justified through measurement, and more context is not necessarily better context.

Although additional evaluation is needed to establish generalizability, this challenge demonstrated how systematic evaluation can inform better AI engineering decisions.My three key takeaways are that high recall does not necessarily mean high-quality context, architectural complexity must be justified through measurement, and more context is not necessarily better context.

Although additional evaluation is needed to establish generalizability, this challenge demonstrated how systematic evaluation can inform better AI engineering decisions.User Question

Can weight gain cause blotchy spots on skin?

## Coach Response

The wellness guide doesn’t contain relevant information linking

weight gain with blotchy skin spots, so I can’t confirm a cause.

Because new or changing blotches can have many causes, consider

having them assessed by a healthcare professional.

## Engineering Observations

The question was outside the intended scope of the wellness corpus,

making it a useful test of knowledge boundaries and responsible

answer generation.

The coach:

- Acknowledged the limitations of its knowledge base.
- Avoided inventing a causal relationship.
- Avoided providing an unsupported medical diagnosis.
- Recommended appropriate professional guidance.
- Communicated its limitations clearly and concisely.

## User Feedback

## User Feedback

The participant expressed satisfaction with the coach's response

and particularly appreciated that it did not fabricate an answer

when relevant information was unavailable.

The participant valued the transparency about the coach's

knowledge limitations and was satisfied with the recommendation

to seek professional guidance.

This feedback suggests that responsible abstention can contribute

to user trust, even when the application cannot directly answer

a question.

## Lessons Learned

An effective retrieval-augmented application must know when

not to answer. Responsible abstention is as important as

retrieving relevant information.

## Potential Improvements

- Add an explicit retrieval relevance threshold.
- Evaluate out-of-domain questions systematically.
- Measure appropriate abstention and unsupported-answer rates.
- Provide clearer information about the coach's scope at the

  beginning of the interaction.

## Conclusion

The coach demonstrated appropriate knowledge-boundary behavior

in this test. Further testing is needed to establish consistency

across unfamiliar and out-of-domain questions.