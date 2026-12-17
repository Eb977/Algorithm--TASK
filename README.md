# AlgoTasks - مشاريع تحليل الخوارزميات (المحاضرات 1 إلى 5)

كل الملفات في فولدر واحد، وكل ملف اسمه بادئ برقم المحاضرة.

| المحاضرة | المشروع | الكود | الاختبار |
|---|---|---|---|
| 1 | Insertion Sort مقابل Merge Sort | `lecture1_insertion_sort_experiment.py` | `lecture1_test_insertion_sort.py` |
| 2 | Max Profit Finder (Divide and Conquer) | `lecture2_max_profit_experiment.py` | `lecture2_test_max_profit.py` |
| 3 | Task Scheduler (Max-Heap) | `lecture3_task_scheduler_experiment.py` | `lecture3_test_scheduler.py` |
| 4 | Word Ladder (BFS) | `lecture4_word_ladder_experiment.py` | `lecture4_test_word_ladder.py` |
| 5 | Huffman Coding (Greedy) | `lecture5_huffman_experiment.py` | `lecture5_test_huffman.py` |

لكل محاضرة ملف نتائج `lectureN_results.csv` ورسم `lectureN_running_time_analysis.png`.

```bash
pip install matplotlib
python lecture1_insertion_sort_experiment.py
python -m unittest discover -p "lecture*_test_*.py"
```
