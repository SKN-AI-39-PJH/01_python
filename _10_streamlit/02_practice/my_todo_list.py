# streamlit, 파일 입출력 등을 이용해서\
# Todo List 바이브 코딩 해보기\

# - 입력된 내용(할 일 목록) 을 파일에 저장\
# - 서버를 킬 때 "할 일 목록"이 저장된 파일을 다시 읽어옴

"""JSON 파일에 할 일 목록을 저장하는 간단한 Streamlit Todo 앱."""

from pathlib import Path

import streamlit as st


# 이 파이썬 파일과 같은 폴더에 데이터 파일을 생성합니다.
TODO_FILE = Path(__file__).with_name("todos.txt")


def load_todos() -> list[dict[str, str | bool]]:
    """TXT 파일에서 할 일과 완료 상태를 읽습니다."""
    if not TODO_FILE.exists():
        return []

    try:
        todos = []
        with TODO_FILE.open("r", encoding="utf-8") as file:
            for line in file:
                status, separator, text = line.rstrip("\n").partition("\t")
                if separator and status in {"0", "1"} and text:
                    todos.append({"text": text, "done": status == "1"})
        return todos
    except OSError:
        st.warning("저장 파일을 읽지 못해 빈 목록으로 시작합니다.")

    return []


def save_todos(todos: list[dict[str, str | bool]]) -> None:
    """할 일 목록을 UTF-8 TXT 파일에 한 줄씩 저장합니다."""
    with TODO_FILE.open("w", encoding="utf-8") as file:
        for todo in todos:
            # 줄바꿈/탭을 공백으로 바꿔 한 할 일이 파일에서 한 줄을 차지하게 합니다.
            text = str(todo["text"]).replace("\t", " ").replace("\r", " ").replace("\n", " ")
            status = "1" if todo["done"] else "0"
            file.write(f"{status}\t{text}\n")


st.set_page_config(page_title="Todo List", page_icon="✅")
st.title("✅ Todo List")
st.caption("할 일은 todos.txt 파일에 저장되어 다음 실행 때도 유지됩니다.")

# Streamlit은 입력 등으로 화면을 다시 그리므로, 최초 실행 때 파일을 읽어
# session_state에 올려 둡니다.
if "todos" not in st.session_state:
    st.session_state.todos = load_todos()

with st.form("add_todo_form", clear_on_submit=True):
    new_todo = st.text_input("새 할 일", placeholder="예: 파이썬 공부하기")
    submitted = st.form_submit_button("추가")

if submitted:
    text = new_todo.strip()
    if text:
        st.session_state.todos.append({"text": text, "done": False})
        save_todos(st.session_state.todos)
        st.rerun()
    else:
        st.warning("할 일 내용을 입력해 주세요.")

st.subheader("할 일 목록")

if st.session_state.todos:
    if st.button("전체 리셋", type="secondary"):
        st.session_state.todos = []
        save_todos(st.session_state.todos)
        st.rerun()

if not st.session_state.todos:
    st.info("아직 할 일이 없습니다. 위에서 할 일을 추가해 보세요.")
else:
    for index, todo in enumerate(st.session_state.todos):
        col_check, col_text, col_delete = st.columns([1, 6, 1])

        with col_check:
            is_done = st.checkbox(
                "완료",
                value=todo["done"],
                key=f"todo_done_{index}",
                label_visibility="collapsed",
            )

        with col_text:
            if is_done:
                st.markdown(f"~~{todo['text']}~~")
            else:
                st.write(todo["text"])

        with col_delete:
            delete_clicked = st.button("삭제", key=f"todo_delete_{index}")

        if is_done != todo["done"]:
            st.session_state.todos[index]["done"] = is_done
            save_todos(st.session_state.todos)

        if delete_clicked:
            st.session_state.todos.pop(index)
            save_todos(st.session_state.todos)
            st.rerun()
