
function switchTab(tab) {
    var tabs = document.querySelectorAll('.tab-btn');
    for (var i = 0; i < tabs.length; i++) {
        tabs[i].classList.remove('active');
    }
    document.querySelector('[data-tab="' + tab + '"]').classList.add('active');
}

function selectQueryType(type, element) {
    var buttons = document.querySelectorAll('.query-type-btn');
    for (var i = 0; i < buttons.length; i++) {
        buttons[i].classList.remove('active');
    }
    
    if (element) {
        element.classList.add('active');
    } else {
        var targetButton = document.querySelector('[data-type="' + type + '"]');
        if (targetButton) {
            targetButton.classList.add('active');
        }
    }
    
    document.getElementById('query_type').value = type;
    
    var selectFields = document.getElementById('select-fields-group');
    var insertFields = document.getElementById('insert-fields-section');
    var updateFields = document.getElementById('update-fields-section');
    var deleteConditions = document.getElementById('delete-conditions-group');
    
    selectFields.style.display = 'none';
    insertFields.style.display = 'none';
    updateFields.style.display = 'none';
    deleteConditions.style.display = 'none';
    
    if (type === 'SELECT') {
        selectFields.style.display = 'block';
    } else if (type === 'INSERT') {
        insertFields.style.display = 'block';
    } else if (type === 'UPDATE') {
        updateFields.style.display = 'block';
    } else if (type === 'DELETE') {
        deleteConditions.style.display = 'block';
    }
}

function toggleSection(header) {
    var section = header.closest('.collapsible');
    section.classList.toggle('collapsed');
}
function addField(field) {
    var input = document.getElementById('select_fields');
    if (field === '*') {
        input.value = '*';
    } else {
        if (input.value === '' || input.value === '*') {
            input.value = field;
        } else {
            input.value = input.value + ', ' + field;
        }
    }
}
function setCondition(condition) {
    var input = document.getElementById('where_conditions');
    if (input.value === '') {
        input.value = condition;
    } else {
        input.value = input.value + ' AND ' + condition;
    }
}

function setJoinCondition(condition) {
    document.getElementById('join_condition').value = condition;
}

function setDeleteCondition(condition) {
    var input = document.getElementById('delete_conditions');
    if (input.value === '') {
        input.value = condition;
    } else {
        input.value = input.value + ' AND ' + condition;
    }
}

function setUpdateField(field) {
    var input = document.getElementById('update_set');
    if (input.value === '') {
        input.value = field;
    } else {
        input.value = input.value + ', ' + field;
    }
}
function clearForm() {
    document.getElementById('sql-form').reset();
    var buttons = document.querySelectorAll('.query-type-btn');
    for (var i = 0; i < buttons.length; i++) {
        buttons[i].classList.remove('active');
    }
    document.querySelector('[data-type="SELECT"]').classList.add('active');
    document.getElementById('query_type').value = 'SELECT';
    
    var selectFields = document.getElementById('select-fields-group');
    var insertFields = document.getElementById('insert-fields-section');
    var updateFields = document.getElementById('update-fields-section');
    var deleteConditions = document.getElementById('delete-conditions-group');
    
    selectFields.style.display = 'block';
    insertFields.style.display = 'none';
    updateFields.style.display = 'none';
    deleteConditions.style.display = 'none';
}
function copyToClipboard() {
    var sqlText = document.querySelector('.sql-code code').textContent;
    var textArea = document.createElement('textarea');
    textArea.value = sqlText;
    document.body.appendChild(textArea);
    textArea.select();
    document.execCommand('copy');
    document.body.removeChild(textArea);
    alert('SQL-запрос скопирован!');
}
function showNotification(message, type) {
    alert(message);
}
function toggleAdvancedConditions() {
    var advanced = document.getElementById('advanced-conditions');
    if (advanced.style.display === 'none') {
        advanced.style.display = 'block';
    } else {
        advanced.style.display = 'none';
    }
}
function saveQuery() {
    var queryName = prompt('Введите название запроса:');
    if (queryName) {
        alert('Запрос "' + queryName + '" сохранен!');
    }
}
function clearOutput() {
    window.location.href = 'http://127.0.0.1:8000/';
}

window.onload = function() {
    selectQueryType('SELECT');
    
    var buttons = document.querySelectorAll('.query-type-btn');
    for (var i = 0; i < buttons.length; i++) {
        buttons[i].onclick = function() {
            selectQueryType(this.getAttribute('data-type'), this);
        };
    }
};
function generateCode() {
    var form = document.getElementById('sql-form');
    var formData = new FormData(form);
    
    fetch('/build-query', {
        method: 'POST',
        body: formData
    })
    .then(response => response.text())
    .then(html => {
        var parser = new DOMParser();
        var doc = parser.parseFromString(html, 'text/html');
        var sqlCode = doc.querySelector('.sql-code pre code');
        
        if (sqlCode) {
            var currentSqlCode = document.querySelector('.sql-code pre code');
            var queryResultContainer = document.querySelector('.query-result-container');
            
            if (currentSqlCode) {
                currentSqlCode.textContent = sqlCode.textContent;
                if (typeof Prism !== 'undefined') {
                    Prism.highlightElement(currentSqlCode);
                }
            } else if (queryResultContainer) {
                var newContent = doc.querySelector('.query-result-container');
                if (newContent) {
                    queryResultContainer.innerHTML = newContent.innerHTML;
                    if (typeof Prism !== 'undefined') {
                        Prism.highlightAll();
                    }
                }
            }
        }
    })
    .catch(error => {
        console.error('Ошибка при генерации кода:', error);
        alert('Ошибка при генерации SQL запроса');
    });
};


document.addEventListener('DOMContentLoaded', function() {
    if (typeof Prism !== 'undefined') {
        Prism.highlightAll();
    }
    
    var activeType = document.getElementById('query_type').value || 'SELECT';
    selectQueryType(activeType);
});

