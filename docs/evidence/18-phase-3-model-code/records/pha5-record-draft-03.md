# STEP 3.2 — Pha 5 record (draft 03: decisions G-P5-1 to G-P5-4; fix of the RF leaf-share check written)

**Status:** written by the implementer on 2026-10-27 at 21:07 +07 (`date` before the write: 21:07:28), in the session
"Step 3.2 pha 5", under the Owner's message headed "Owner, 21:03 NGÀY 27/10/2026". Drafts 01 and 02 stand; the results of
proof P5-R at `7289126` (draft 02) stay recorded, run 1 row J and run 3 rows B and C failed and BLOCKED. The fix is
written in the working tree and not committed; no copy, no proof and no test run in this turn. The Pha 5 gate line is
the Owner's.

## 1. The Owner's decisions (21:03), in the Owner's words

- **G-P5-1 (RF leaf share, run 1 row J): (a).** Một commit chỉ sửa test: thay phép so predict_proba chính xác giữa các
  forest bằng phép so cấu trúc từng cây (số node, feature, threshold, nhánh con) và số dòng ở mỗi lá; mỗi điều kiện con
  có một dòng kết quả riêng. Mốc đã đăng ký "share lấy theo số dòng fit, làm tròn lên" giữ nguyên; chỉ đổi cách đo, vì
  cách đo cũ nhạy với thứ tự cộng song song (suy luận [I], dẫn _forest.py). Danh sách nhãn mới và câu chữ từng dòng đưa
  tôi duyệt trước khi commit. Ghi phát hiện [I] "predict_proba của RF với n_jobs > 1 có thể lệch bit cuối giữa hai lần
  dựng" làm đầu vào cho Pha 6 (S8) và contract STEP 3.3; không thêm dòng nào đo trực tiếp điều đó ở Pha 5.
- **G-P5-2 (LightGBM leaf minimum, run 3 row B): (a).** Ghi là hành vi thư viện khác mốc đã duyệt: min_child_samples
  không bảo đảm số dòng tối thiểu chính xác ở mỗi lá và đổi theo trọng số dưới CW. Suy luận [I] của phiên cố vấn: mã
  histogram của LightGBM ước lượng số dòng của nhánh từ tổng hessian rồi mới so với min_data_in_leaf; chưa kiểm được
  trên mã biên dịch của 4.7.0. Check này giữ BLOCKED kèm quyết định này; không đổi quy đổi đã đăng ký ở Pha 5; ghi thành
  hạn chế CW cho luận văn, đầu vào contract STEP 3.5, và một hàng OD-P3-n về cách protocol mô tả min_child_samples,
  quyết trước contract STEP 3.4.
- **G-P5-3 (UD-17, run 3 row C): (a).** Ghi đáp án: seed của LightGBM lái mẫu dòng dựng bin. Theo protocol §17.2: kỳ
  vọng check 5 giữ nguyên, S8 giữ AWAITING EVIDENCE (UD-17), không có contract STEP 3.3 cho tới khi tôi xem xét; Pha 6
  chạy check 5 với kỳ vọng không đổi; các phương án cho LightGBM đưa tôi trước contract STEP 3.3.
- **G-P5-4 (gate M7):** giữ Pha 5 cho tới khi chạy xong bản sửa của G-P5-1; khi đó, nếu check RF đạt, Pha 5 qua theo
  quyết định của tôi với M7 ghi BLOCKED ở hai check LightGBM kèm G-P5-2 và G-P5-3, như Pha 1 (R-P1-1).

### 1.1 Carried forward

| Item | Content | Goes to |
|---|---|---|
| CF-P5-1 | `[I]` the class probabilities of a random forest fitted with `n_jobs` above one are summed over its trees in the order in which the threads finish (scikit-learn 1.9.0 `ensemble/_forest.py` lines 704 to 714 and 956 to 957), so `predict_proba` of two identical forests can differ in the last bits; no Pha 5 line measures it | Pha 6 (S8) and the STEP 3.3 contract |
| CF-P5-2 | LightGBM `min_child_samples` does not guarantee an exact minimum of rows per leaf and changes with the weights under CW (run 3 row B); the registered conversion unchanged in Pha 5 | the CW limitation of the thesis; the STEP 3.5 contract; an `OD-P3-n` row on how the protocol describes `min_child_samples`, decided before the STEP 3.4 contract |
| CF-P5-3 | UD-17 answered on synthetic data: the LightGBM seed drives the row sample of the bin construction; the check-5 expectation of §17.2 not edited; S8 AWAITING EVIDENCE | Pha 6 (check 5 with its expectation unchanged); the options for LightGBM to the Owner before the STEP 3.3 contract |

## 2. The fix (working tree, not committed)

Read under OD32-14 before the edit: `tests/test_models_library_checks.py`, latest commit that changed it
`72891262662f1abf22508fd14fc24c5879586ffd`, SHA-256 at that commit and in the tree
`815b81df44de857fdab8163c2913add9cabe0294ebfefca1e44eec18d65e82b3`, `git diff --quiet HEAD --` exit 0. The `rtk` hook
check of this turn ended with `267 total`.

After the edit: 732 lines, SHA-256 `6b6a54a417f7fadb0ac5923f8801ca2fd380490ca22400cee48350b2a0bcf376`; 33 lines added and
9 removed. Static check (parse only): no governance note, no control or format character, no `data/` or `artifacts/`
path string, no seal or holdout word, no test name with a digit, no label with a numeric character, a colon or a
non-ASCII character; 17 test functions; longest line 120. Only the RF leaf-share check changes: its labels, two new
helpers and its measurement. `git --no-pager diff -U0 -- tests/test_models_library_checks.py` (exit 0):

```text
@@ -85 +85,8 @@ CHECKS = {
-            "random forest, a float leaf share is taken of the fit rows and rounded up",
+            "random forest, the leaf minimums rounded up from the fit rows and from the drawn rows "
+            "differ in this check",
+            "random forest, every tree of the float leaf share has the nodes, split features, thresholds and children "
+            "of the tree with the leaf minimum rounded up from the fit rows",
+            "random forest, every leaf of the float leaf share holds as many distinct drawn rows as the matching leaf "
+            "with the leaf minimum rounded up from the fit rows",
+            "random forest, the trees of the float leaf share differ from those with the leaf minimum rounded up "
+            "from the drawn rows",
@@ -350,0 +358,14 @@ def _signal_leads(totals):
+def _same_structure(first, second):
+    """Return whether two fitted trees have the same nodes, split features, thresholds and children."""
+    a, b = first.tree_, second.tree_
+    return a.node_count == b.node_count and all(
+        np.array_equal(getattr(a, name), getattr(b, name))
+        for name in ("feature", "threshold", "children_left", "children_right")
+    )
+
+
+def _leaf_rows(tree):
+    """Return the number of distinct drawn rows in each leaf of a fitted tree, in node order."""
+    return tree.tree_.n_node_samples[tree.tree_.children_left == -1]
+
+
@@ -547,7 +568,6 @@ def test_random_forest_float_leaf_share_with_bootstrap_and_float_max_samples(tmp
-    predictions = share_forest.predict_proba(train)[:, 1]
-    share_held = (
-        fit_rows_minimum != draws_minimum
-        and np.array_equal(predictions, fit_rows_forest.predict_proba(train)[:, 1])
-        and [tree.tree_.node_count for tree in share_forest.estimators_]
-        == [tree.tree_.node_count for tree in fit_rows_forest.estimators_]
-        and not np.array_equal(predictions, draws_forest.predict_proba(train)[:, 1])
+    # Trees are compared by structure: the threaded sum of the tree probabilities has no fixed order.
+    pairs = list(zip(share_forest.estimators_, fit_rows_forest.estimators_))
+    structure_held = all(_same_structure(first, second) for first, second in pairs)
+    leaf_rows_held = all(np.array_equal(_leaf_rows(first), _leaf_rows(second)) for first, second in pairs)
+    draws_differ = not all(
+        _same_structure(first, second) for first, second in zip(share_forest.estimators_, draws_forest.estimators_)
@@ -561 +581,5 @@ def test_random_forest_float_leaf_share_with_bootstrap_and_float_max_samples(tmp
-    assert _record(tmp_path_factory, "random-forest-leaf-share", [share_held, draws_held, leaf_held])
+    assert _record(
+        tmp_path_factory,
+        "random-forest-leaf-share",
+        [fit_rows_minimum != draws_minimum, structure_held, leaf_rows_held, draws_differ, draws_held, leaf_held],
+    )
```

The three forests (float share; integer `ceil(share × fit rows)`; integer `ceil(share × draws)`) are built as before,
with the registered constructor, 20 trees, `max_samples` 0.5, `random_state` 42. Each tree is fitted in one thread from
its own seed, so its structure does not depend on the order of the threads; the probabilities are no longer compared.
`n_node_samples` counts the distinct drawn rows of a node (scikit-learn 1.9.0 `tree/_splitter.pyx` lines 168 to 179).

## 3. New labels for the Owner's approval (G-P5-1)

The check line is unchanged: `random forest, a float leaf share with bootstrap and a float max_samples`. Its behaviour
lines, in order (the composite line "random forest, a float leaf share is taken of the fit rows and rounded up" is
replaced by the first four):

| # | Line, written verbatim before `: as registered: yes` or `: as registered: no` | Sub-condition | Reference |
|---|---|---|---|
| 1 | `random forest, the leaf minimums rounded up from the fit rows and from the drawn rows differ in this check` | the two integer minimums of the check differ, so the check can tell the fit rows from the drawn rows | guard of the check |
| 2 | `random forest, every tree of the float leaf share has the nodes, split features, thresholds and children of the tree with the leaf minimum rounded up from the fit rows` | for each of the 20 trees: `node_count`, `feature`, `threshold`, `children_left`, `children_right` equal to those of the matching tree of the forest with `min_samples_leaf = ceil(share × fit rows)` | §10.6 "float share"; OD-P3-71 |
| 3 | `random forest, every leaf of the float leaf share holds as many distinct drawn rows as the matching leaf with the leaf minimum rounded up from the fit rows` | for each tree, `n_node_samples` of the leaves equal to those of the matching tree | as line 2 |
| 4 | `random forest, the trees of the float leaf share differ from those with the leaf minimum rounded up from the drawn rows` | at least one tree differs in structure from the matching tree of the forest with `min_samples_leaf = ceil(share × draws)` | control of the check |
| 5 | `random forest, a float max_samples draws that share of the fit rows for each tree` | unchanged | §8 |
| 6 | `random forest, every leaf holds at least the leaf minimum of the distinct rows drawn for its tree` | unchanged | OD-P3-71 (documenting) |

The check passes only when every line holds; a "no" on any line is BLOCKED and goes to the Owner, as before.

## 4. Next, after the approval and the commit

The commit set is `commit-set-pha5-fix2-draft-01.md` (H1 to H7). Then: M1 at the fix commit; copy 10 of that commit
under contract §E, its name list compared with copy 09 (expected: the same 66 names, 58 files; 57 files byte-equal and
only `tests/test_models_library_checks.py` changed); a new proof whose runs repeat the node-ID sets of P5-R (the M7
evidence then rests on one commit and one copy); its acceptance by the Owner before any run.

## 5. State left

- Repository: branch `step-3-2-models` at `72891262662f1abf22508fd14fc24c5879586ffd`; `tests/test_models_library_checks.py`
  changed in the working tree, not staged.
- Copy 09 untouched since its runs. No copy 10.
- Pha 6 not started.
