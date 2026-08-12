CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    done BOOLEAN NOT NULL DEFAULT 0
);

insert into tasks (title, done) values ('Task 1', 0), ('Task 2', 1), ('Task 3', 0);
