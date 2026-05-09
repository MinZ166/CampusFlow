# Database Snapshot (`eduguard.db`)

## Table: `students`

| id | first_name | last_name | grade | section | school | overall_grade | behavior_note |
|---|---|---|---|---|---|---|---|
| 1 | Alex | Johnson | Grade 10 | A | Springfield High | A- | Good, but talkative in Math class. |

## Table: `subjects`

| id | name |
|---|---|
| 1 | Math |
| 2 | Science |
| 3 | History |
| 4 | English |

## Table: `attendance`

| id | student_id | date | status | notes |
|---|---|---|---|---|
| 1 | 1 | 2023-10-25 | Absent | Missed 1st period (Math). |
| 2 | 1 | 2023-10-24 | Present | NULL |
| 3 | 1 | 2023-10-23 | Present | NULL |

## Table: `grades`

| id | student_id | subject_id | test_name | score | letter_grade | date |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | Midterm | 88.0 | B+ | 2023-10-15 |
| 2 | 1 | 2 | Science Project | 95.0 | A | 2023-10-24 |
| 3 | 1 | 3 | Chapter 4 Quiz | 90.0 | A- | 2023-10-20 |
| 4 | 1 | 4 | Essay 1 | 82.0 | B | 2023-10-10 |
| 5 | 1 | 1 | Pop Quiz | 65.0 | D | 2023-11-01 |

## Table: `homework`

| id | student_id | subject_id | title | due_date | status |
|---|---|---|---|---|---|
| 1 | 1 | 3 | History Essay | 2023-10-26 | Pending |
| 2 | 1 | 1 | Math Worksheet | 2023-10-27 | Pending |
| 3 | 1 | 2 | Lab Report | 2023-10-24 | Completed |

## Table: `alerts`

| id | student_id | type | title | message | created_at |
|---|---|---|---|---|---|
| 1 | 1 | urgent | Absence Alert | Alex was absent for 1st period (Math) today. | 2026-05-08 18:37:28 |
| 2 | 1 | success | Grade Update | Science project graded: 95/100 (A). Excellent work! | 2026-05-08 18:37:28 |
| 3 | 1 | warning | Homework Reminder | History essay is due tomorrow. | 2026-05-08 18:37:28 |

