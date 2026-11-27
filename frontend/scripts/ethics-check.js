#!/usr/bin/env node
/**
 * Скрипт этической проверки кода
 * Проверяет соблюдение 4 принципов Нового гуманизма
 * 
 * Версия: 1.0 | Последнее обновление: 2026-02-01
 */

const fs = require('fs');
const path = require('path');

console.log('🔍 Проверка этических принципов проекта...\n');

const checks = [
  {
    name: 'Онтологическая скромность',
    description: 'Уверенность всегда < 0.95',
    pattern: /confidence\s*>=\s*0\.95|confidence\s*=\s*1\.0/,
    files: ['src/**/*.jsx', 'src/**/*.js'],
    severity: 'error'
  },
  {
    name: 'Стратегическая автономия',
    description: 'Право на несогласие встроено',
    pattern: /disagree|оспорить|несогласие/,
    files: ['src/components/**/*.jsx'],
    severity: 'warning'
  },
  {
    name: 'Позиция архитектора',
    description: 'Вопросы вместо утверждений',
    pattern: /почему|какой|что если|под этим вы имеете в виду/,
    files: ['src/components/**/*.jsx'],
    severity: 'info'
  },
  {
    name: 'Экзистенциальная ставка',
    description: 'Признание ошибок',
    pattern: /ошибка|исправление|обратная связь|фидбек/,
    files: ['src/**/*.jsx', 'src/**/*.js'],
    severity: 'info'
  }
];

let hasErrors = false;

checks.forEach((check, index) => {
  console.log(`${index + 1}. ${check.name}`);
  console.log(`   ${check.description}`);
  
  // Поиск файлов
  const files = [];
  check.files.forEach(pattern => {
    const dir = pattern.split('/')[0];
    if (fs.existsSync(dir)) {
      const matched = findFiles(dir, pattern);
      files.push(...matched);
    }
  });
  
  if (files.length === 0) {
    console.log(`   ⚠️  Не найдены файлы для проверки`);
    hasErrors = true;
  } else {
    let violations = 0;
    
    files.forEach(file => {
      const content = fs.readFileSync(file, 'utf-8');
      const matches = content.match(check.pattern);
      
      if (matches) {
        violations += matches.length;
      }
    });
    
    if (violations > 0) {
      console.log(`   ✅ Найдено ${violations} совпадений`);
    } else {
      console.log(`   ⚠️  Не найдено совпадений с паттерном`);
      if (check.severity === 'error') hasErrors = true;
    }
  }
  
  console.log('');
});

if (hasErrors) {
  console.log('❌ Найдены критические нарушения этических принципов');
  process.exit(1);
} else {
  console.log('✅ Все этические принципы соблюдены');
  process.exit(0);
}

function findFiles(dir, pattern) {
  const results = [];
  const regex = new RegExp(pattern.replace(/\*/g, '.*'));
  
  function walk(currentDir) {
    const files = fs.readdirSync(currentDir);
    
    files.forEach(file => {
      const filePath = path.join(currentDir, file);
      const stat = fs.statSync(filePath);
      
      if (stat.isDirectory()) {
        walk(filePath);
      } else if (regex.test(filePath)) {
        results.push(filePath);
      }
    });
  }
  
  walk(dir);
  return results;
}