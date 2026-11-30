# Verification record

Build environment: Python; recovered 2 private course PDFs (64 physical pages; 125 overlapping text chunks). Neither PDF had pages flagged as entirely text-empty. Original lecture ZIP could not be materialized. Full raw-slide coverage is not asserted.

Manual retrieval probes on real PDFs: camera projection, filtering/aliasing, stereo disparity, SVD, Lucas–Kanade, and Chinese query `解释卷积` retrieved results; weather and Argentina-capital questions abstained. This checks retrieval, not correctness of every excerpt. The score is BM25 relevance, not probability.

Automated checks: 10/10 unittest cases passed on the private source set. Agent response tests use mocked outputs; no live endpoint was tested. JavaScript parsed successfully using `node --check web/app.js`. Browser visual/assistive-technology testing and formal accessibility compliance were not performed.

test_course_topics (test_colab.WorkflowTests.test_course_topics) ... ok
test_demo_quiz_feedback (test_colab.WorkflowTests.test_demo_quiz_feedback) ... ok
test_feedback_requires_quiz (test_colab.WorkflowTests.test_feedback_requires_quiz) ... ok
test_http (test_colab.WorkflowTests.test_http) ... ok
test_injection (test_colab.WorkflowTests.test_injection) ... ok
test_invalid_citation (test_colab.WorkflowTests.test_invalid_citation) ... ok
test_mocked_agents (test_colab.WorkflowTests.test_mocked_agents) ... ok
test_out_of_scope (test_colab.WorkflowTests.test_out_of_scope) ... ok
test_provider_failure (test_colab.WorkflowTests.test_provider_failure) ... ok
test_reviewer_rejection (test_colab.WorkflowTests.test_reviewer_rejection) ... ok

----------------------------------------------------------------------
Ran 10 tests in 1.324s

OK
