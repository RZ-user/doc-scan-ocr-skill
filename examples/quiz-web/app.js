(function () {
  "use strict";

  var state = {
    questions: [],
    currentIndex: 0,
    answers: {},
    submitted: {}
  };

  var typeLabels = {
    single: "单选题",
    multiple: "多选题",
    judge: "判断题",
    true_false: "判断题"
  };

  var els = {
    scoreText: document.getElementById("scoreText"),
    progressText: document.getElementById("progressText"),
    progressBar: document.getElementById("progressBar"),
    questionMap: document.getElementById("questionMap"),
    typeBadge: document.getElementById("typeBadge"),
    sourceText: document.getElementById("sourceText"),
    questionStem: document.getElementById("questionStem"),
    answerForm: document.getElementById("answerForm"),
    feedback: document.getElementById("feedback"),
    prevButton: document.getElementById("prevButton"),
    nextButton: document.getElementById("nextButton"),
    submitButton: document.getElementById("submitButton"),
    restartButton: document.getElementById("restartButton"),
    embeddedQuestions: document.getElementById("embeddedQuestions")
  };

  function getEmbeddedData() {
    return JSON.parse(els.embeddedQuestions.textContent);
  }

  function normalizeQuestions(payload) {
    var questions = Array.isArray(payload) ? payload : payload.questions;

    if (!Array.isArray(questions)) {
      return [];
    }

    return questions
      .filter(function (question) {
        return question && question.stem && Array.isArray(question.options);
      })
      .map(function (question, index) {
        var type = question.type || "single";
        var normalizedAnswer = normalizeAnswer(question.answer);

        return {
          id: question.id || "question-" + String(index + 1),
          type: type,
          stem: question.stem,
          options: question.options.map(function (option, optionIndex) {
            if (typeof option === "string") {
              return {
                id: String.fromCharCode(65 + optionIndex),
                text: option
              };
            }

            return {
              id: String(option.id || String.fromCharCode(65 + optionIndex)),
              text: String(option.text || "")
            };
          }),
          answer: normalizedAnswer,
          explanation: question.explanation || "暂无解析。",
          ocr: question.ocr || {},
          source: question.source || {}
        };
      });
  }

  function normalizeAnswer(answer) {
    if (Array.isArray(answer)) {
      return answer.map(String).sort();
    }

    if (typeof answer === "boolean") {
      return [answer ? "A" : "B"];
    }

    if (typeof answer === "string") {
      return answer
        .split(/[,\s，、]+/)
        .filter(Boolean)
        .map(String)
        .sort();
    }

    return [];
  }

  function sameSet(left, right) {
    if (left.length !== right.length) {
      return false;
    }

    return left.every(function (value, index) {
      return value === right[index];
    });
  }

  function getCurrentQuestion() {
    return state.questions[state.currentIndex];
  }

  function getSelected(questionId) {
    return state.answers[questionId] || [];
  }

  function setSelected(questionId, values) {
    state.answers[questionId] = values.slice().sort();
  }

  function isCorrect(question) {
    return sameSet(getSelected(question.id), question.answer);
  }

  function getScore() {
    return state.questions.reduce(function (score, question) {
      return score + (state.submitted[question.id] && isCorrect(question) ? 1 : 0);
    }, 0);
  }

  function getSubmittedCount() {
    return Object.keys(state.submitted).length;
  }

  function render() {
    if (!state.questions.length) {
      renderEmptyState();
      return;
    }

    renderQuestionMap();
    renderQuestion();
    renderStatus();
  }

  function renderEmptyState() {
    els.questionStem.textContent = "没有可用题目";
    els.answerForm.innerHTML = "";
    els.feedback.hidden = false;
    els.feedback.className = "feedback";
    els.feedback.innerHTML = "<strong>读取失败</strong><span>请检查 questions.sample.json 或内置题目数据。</span>";
    els.submitButton.disabled = true;
    els.prevButton.disabled = true;
    els.nextButton.disabled = true;
    els.restartButton.disabled = true;
  }

  function renderStatus() {
    var total = state.questions.length;
    var submitted = getSubmittedCount();
    var percent = total ? Math.round((submitted / total) * 100) : 0;

    els.scoreText.textContent = String(getScore());
    els.progressText.textContent = submitted + " / " + total;
    els.progressBar.style.width = percent + "%";
  }

  function renderQuestionMap() {
    els.questionMap.innerHTML = "";

    state.questions.forEach(function (question, index) {
      var button = document.createElement("button");
      button.type = "button";
      button.className = "map-button";
      button.textContent = String(index + 1);

      if (index === state.currentIndex) {
        button.classList.add("current");
      }

      if (state.submitted[question.id]) {
        button.classList.add(isCorrect(question) ? "correct" : "wrong");
      }

      button.addEventListener("click", function () {
        state.currentIndex = index;
        render();
      });

      els.questionMap.appendChild(button);
    });
  }

  function renderQuestion() {
    var question = getCurrentQuestion();
    var locked = Boolean(state.submitted[question.id]);
    var selected = getSelected(question.id);
    var inputType = question.type === "multiple" ? "checkbox" : "radio";

    els.typeBadge.textContent = typeLabels[question.type] || typeLabels.single;
    els.sourceText.textContent = formatSource(question);
    els.questionStem.textContent = question.stem;
    els.answerForm.innerHTML = "";

    question.options.forEach(function (option) {
      var label = document.createElement("label");
      var input = document.createElement("input");
      var text = document.createElement("span");
      var optionText = document.createElement("span");

      label.className = "option";
      input.type = inputType;
      input.name = "answer";
      input.value = option.id;
      input.checked = selected.indexOf(option.id) !== -1;
      input.disabled = locked;

      text.className = "option-id";
      text.textContent = option.id;
      optionText.textContent = option.text;

      if (locked) {
        label.classList.add("locked");
        if (question.answer.indexOf(option.id) !== -1) {
          label.classList.add("correct");
        } else if (selected.indexOf(option.id) !== -1) {
          label.classList.add("incorrect");
        }
      }

      input.addEventListener("change", function () {
        updateSelection(question, inputType);
      });

      label.appendChild(input);
      label.appendChild(text);
      label.appendChild(optionText);
      els.answerForm.appendChild(label);
    });

    renderFeedback(question);
    els.prevButton.disabled = state.currentIndex === 0;
    els.nextButton.disabled = state.currentIndex === state.questions.length - 1;
    els.submitButton.disabled = locked;
    els.submitButton.textContent = locked ? "已提交" : "提交";
  }

  function formatSource(question) {
    if (question.source && (question.source.file || question.source.originalNumber)) {
      var file = question.source.file ? question.source.file.split(/[\\/]/).pop() : "source";
      var originalNumber = question.source.originalNumber ? " · No. " + question.source.originalNumber : "";
      return file + originalNumber;
    }

    var page = question.ocr && question.ocr.page ? "Page " + question.ocr.page : "Page -";
    var number = question.ocr && question.ocr.questionNo ? " · No. " + question.ocr.questionNo : "";
    return page + number;
  }

  function updateSelection(question, inputType) {
    var checked = Array.prototype.slice
      .call(els.answerForm.querySelectorAll("input:checked"))
      .map(function (input) {
        return input.value;
      });

    if (inputType === "radio") {
      checked = checked.slice(-1);
    }

    setSelected(question.id, checked);
    renderStatus();
  }

  function renderFeedback(question) {
    if (!state.submitted[question.id]) {
      els.feedback.hidden = true;
      els.feedback.innerHTML = "";
      els.feedback.className = "feedback";
      return;
    }

    var correct = isCorrect(question);
    var answerText = formatAnswer(question);

    els.feedback.hidden = false;
    els.feedback.className = "feedback " + (correct ? "correct" : "wrong");
    els.feedback.innerHTML =
      "<strong>" +
      (correct ? "回答正确" : "回答错误") +
      "</strong>" +
      "<div>正确答案：" +
      escapeHtml(answerText) +
      "</div>" +
      "<div>解析：" +
      escapeHtml(question.explanation) +
      "</div>";
  }

  function formatAnswer(question) {
    return question.answer
      .map(function (answerId) {
        var option = question.options.find(function (item) {
          return item.id === answerId;
        });

        return option ? answerId + ". " + option.text : answerId;
      })
      .join("；");
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function submitCurrent() {
    var question = getCurrentQuestion();
    var selected = getSelected(question.id);

    if (!selected.length) {
      els.feedback.hidden = false;
      els.feedback.className = "feedback";
      els.feedback.innerHTML = "<strong>尚未作答</strong><span>请先选择答案。</span>";
      return;
    }

    state.submitted[question.id] = true;
    render();
  }

  function restart() {
    state.currentIndex = 0;
    state.answers = {};
    state.submitted = {};
    render();
  }

  function bindEvents() {
    els.prevButton.addEventListener("click", function () {
      state.currentIndex = Math.max(0, state.currentIndex - 1);
      render();
    });

    els.nextButton.addEventListener("click", function () {
      state.currentIndex = Math.min(state.questions.length - 1, state.currentIndex + 1);
      render();
    });

    els.submitButton.addEventListener("click", submitCurrent);
    els.restartButton.addEventListener("click", restart);
  }

  function loadQuestions() {
    return fetch("questions.sample.json", { cache: "no-store" })
      .then(function (response) {
        if (!response.ok) {
          throw new Error("Cannot load questions.sample.json");
        }

        return response.json();
      })
      .catch(getEmbeddedData);
  }

  bindEvents();
  loadQuestions().then(function (payload) {
    state.questions = normalizeQuestions(payload);
    render();
  });
})();
