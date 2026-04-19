# 📘 MyLang — شرح كامل للغة البرمجة

> **ملاحظة:** هذا الملف يشرح كل سطر وكل قاعدة في ملف `language.grm` وكيف تعمل في `interpreter.py`  
> اقراه كويس قبل الامتحان، كل حاجة موجودة هنا 👇

---

## 📋 جدول المحتويات

1. [ما هو Gold Parser؟](#-ما-هو-gold-parser)
2. [هيكل ملف الـ Grammar](#-هيكل-ملف-الـ-grammar)
3. [رأس الملف — الـ Header](#-رأس-الملف--الـ-header)
4. [الـ Terminals — الوحدات الأساسية](#-الـ-terminals--الوحدات-الأساسية)
5. [الـ Comments — التعليقات](#-الـ-comments--التعليقات)
6. [قواعد الـ Grammar — Grammar Rules](#-قواعد-الـ-grammar--grammar-rules)
7. [Declaration Statement — جملة التصريح](#1️⃣-declaration-statement--جملة-التصريح)
8. [Assignment Statement — جملة الإسناد](#2️⃣-assignment-statement--جملة-الإسناد)
9. [If / If-Else Statement — جملة الشرط](#3️⃣-if--if-else-statement--جملة-الشرط)
10. [For Loop — حلقة التكرار](#4️⃣-for-loop--حلقة-التكرار)
11. [Method Declaration & Calling — التوابع](#5️⃣-method-declaration--calling--التوابع)
12. [Expressions — التعبيرات الحسابية](#6️⃣-expressions--التعبيرات-الحسابية)
13. [Block — الكتلة البرمجية](#7️⃣-block--الكتلة-البرمجية)
14. [كيف يعمل الـ Interpreter؟](#-كيف-يعمل-الـ-interpreter)
15. [ملخص سريع للمراجعة](#-ملخص-سريع-للمراجعة)

---

## 🔵 ما هو Gold Parser؟

**Gold Parser** هو أداة بتساعدك تبني لغة برمجة خاصة بيك.  
إنت بتكتبله قواعد اللغة (زي قواعد النحو في العربي) في ملف اسمه `.grm`  
وهو بيحول القواعد دي لـ **جداول LALR** — يعني جداول بتقول للبرنامج "لو شفت الكلمة دي بعد الكلمة دي، افعل كذا".

### المصطلحات المهمة:

| المصطلح | المعنى |
|---------|--------|
| **Terminal** | كلمة أو رمز مباشر في الكود زي `int` أو `;` أو `=` |
| **Non-Terminal** | قاعدة مركبة مكونة من Terminals أو Non-Terminals تانية زي `<Expr>` |
| **Production Rule** | قاعدة بتقول "الحاجة دي مكونة من إيه" |
| **BNF Notation** | الطريقة اللي بنكتب بيها القواعد: `<اسم> ::= محتوى` |
| `::=` | يعني "يُعرَّف بـ" |
| `\|` | يعني "أو" — يعني فيه أكتر من شكل |

---

## 📁 هيكل ملف الـ Grammar

الملف `language.grm` مقسوم لـ 4 أجزاء:

```
1. Header      ← معلومات عن اللغة (الاسم، المؤلف، إلخ)
2. Terminals   ← الوحدات الأساسية (أرقام، كلمات، رموز)
3. Comments    ← إزاي بنكتب تعليق في الكود
4. Rules       ← القواعد النحوية للغة
```

---

## 📌 رأس الملف — الـ Header

```grm
"Name"     = 'MyLang'
"Author"   = 'Student'
"Version"  = '1.0'
"About"    = 'Grammar covering Declaration, Assignment, If/Else, For loops, Methods'

"Start Symbol" = <Program>
```

### شرح كل سطر:

| السطر | المعنى |
|-------|--------|
| `"Name"` | اسم اللغة اللي بنبنيها |
| `"Author"` | اسم المبرمج اللي عمل اللغة |
| `"Version"` | رقم الإصدار |
| `"About"` | وصف مختصر للغة |
| `"Start Symbol"` | **مهم جداً** — من أين يبدأ Gold Parser؟ يبدأ من القاعدة `<Program>` |

> 💡 **الـ Start Symbol** هو أول قاعدة بيبدأ منها التحليل — زي الجملة الرئيسية في النحو.

---

## 🔤 الـ Terminals — الوحدات الأساسية

الـ Terminals هي أصغر وحدة في اللغة — زي الكلمات في اللغة الإنجليزية.

```grm
{Letter}      = {a-z} + {A-Z}
{Digit}       = {0-9}
{AlphaNum}    = {Letter} + {Digit} + [_]

Identifier    = {Letter} {AlphaNum}*
IntLiteral    = {Digit}+
FloatLiteral  = {Digit}+ '.' {Digit}+
StringLiteral = '"' {Printable}* '"'
BoolLiteral   = 'true' | 'false'
```

### شرح تفصيلي:

#### `{Letter} = {a-z} + {A-Z}`
- بنعرف **مجموعة** اسمها `Letter`
- بتشمل كل الحروف الصغيرة من a لـ z **زائد** الحروف الكبيرة من A لـ Z
- الأقواس `{}` دي بتعني "مجموعة من الحروف"

#### `{Digit} = {0-9}`
- مجموعة الأرقام من 0 لـ 9

#### `{AlphaNum} = {Letter} + {Digit} + [_]`
- مجموعة تشمل الحروف + الأرقام + الـ underscore `_`
- `[_]` يعني الحرف `_` بالذات

#### `Identifier = {Letter} {AlphaNum}*`
- الـ Identifier هو **اسم المتغير أو الدالة**
- لازم يبدأ بـ **حرف** (مش رقم)
- بعده ممكن يجي أي عدد من الحروف أو الأرقام أو `_`
- علامة `*` تعني "صفر أو أكتر"
- **أمثلة صح:** `x`, `myVar`, `counter1`, `student_name`
- **أمثلة غلط:** `1name` (بيبدأ برقم), `my-var` (فيه -)

#### `IntLiteral = {Digit}+`
- رقم صحيح
- علامة `+` تعني "واحد أو أكتر"
- **أمثلة:** `0`, `42`, `1000`

#### `FloatLiteral = {Digit}+ '.' {Digit}+`
- رقم عشري
- لازم يكون فيه أرقام قبل النقطة وبعدها
- **أمثلة:** `3.14`, `0.5`, `100.0`

#### `StringLiteral = '"' {Printable}* '"'`
- نص بين علامتي تنصيص
- `{Printable}` يعني أي حرف قابل للطباعة
- **أمثلة:** `"Hello"`, `"Ahmed"`, `"123"`

#### `BoolLiteral = 'true' | 'false'`
- قيمة منطقية
- إما `true` (صح) أو `false` (غلط)
- `|` هنا تعني "أو"

---

## 💬 الـ Comments — التعليقات

```grm
Comment Line  = '//'
Comment Start = '/*'
Comment End   = '*/'
```

### أنواع التعليقات في اللغة:

**1. تعليق على سطر واحد:**
```
// هذا تعليق على سطر واحد
int x = 5; // أو في نهاية السطر
```

**2. تعليق على أكثر من سطر:**
```
/* هذا تعليق
   يمتد على
   أكتر من سطر */
```

> 💡 الـ Gold Parser بيتجاهل التعليقات تلقائياً — مش بتأثر على الكود.

---

## ⚙️ قواعد الـ Grammar — Grammar Rules

### `<Program>` و `<StmtList>`

```grm
<Program>   ::= <StmtList>

<StmtList>  ::= <Stmt> <StmtList>
             |
```

**الشرح:**
- `<Program>` هو البرنامج كله — بيتكون من قائمة جمل `<StmtList>`
- `<StmtList>` هي قائمة الجمل — وهي:
  - إما **جملة** ثم **بقية الجمل** (ده اللي بيخلي البرنامج يقرأ أكتر من جملة)
  - أو **فاضي** (يعني البرنامج ممكن يكون فاضي!)
- الـ Production الفاضي `|` ده بيسمى **Empty Production** أو **Epsilon**

**مثال — البرنامج ده قائمة جمل:**
```
int x = 5;      ← Stmt
int y = 10;     ← Stmt
print(x);       ← Stmt
```

### `<Stmt>` — الجملة الواحدة

```grm
<Stmt> ::= <DeclStmt>
        |  <AssignStmt>
        |  <IfStmt>
        |  <ForStmt>
        |  <ForEachStmt>
        |  <ForRangeStmt>
        |  <MethodDecl>
        |  <MethodCallStmt>
        |  <ReturnStmt>
```

**الشرح:**
- الجملة `<Stmt>` ممكن تكون واحدة من 9 أنواع
- ده بيسمى **Alternative Productions** — يعني بدائل
- الـ Parser بيشوف الـ Token الجاي ويقرر إيه النوع المناسب

---

## 1️⃣ Declaration Statement — جملة التصريح

### في الـ Grammar:

```grm
<DeclStmt>  ::= <Type> Identifier ';'
             |  <Type> Identifier '=' <Expr> ';'

<Type>      ::= 'int'
             |  'float'
             |  'string'
             |  'bool'
             |  'void'
```

### شرح القاعدة:

**الشكل الأول:** `<Type> Identifier ';'`
- تصريح بدون قيمة ابتدائية
- مثال: `int x;` — بنقول "فيه متغير اسمه x من نوع int"

**الشكل الثاني:** `<Type> Identifier '=' <Expr> ';'`
- تصريح مع قيمة ابتدائية
- مثال: `int x = 5;` — بنقول "فيه متغير x من نوع int وقيمته 5"

### أنواع البيانات `<Type>`:

| النوع | يُستخدم لـ | أمثلة |
|-------|-----------|--------|
| `int` | أرقام صحيحة | `5`, `-3`, `100` |
| `float` | أرقام عشرية | `3.14`, `0.5` |
| `string` | نصوص | `"Hello"`, `"Ahmed"` |
| `bool` | قيم منطقية | `true`, `false` |
| `void` | للدوال التي لا ترجع قيمة | — |

### أمثلة كاملة:

```
int    age    = 20;        ← int مع قيمة
float  gpa    = 3.75;      ← float مع قيمة
string name   = "Alice";   ← string مع قيمة
bool   passed = true;      ← bool مع قيمة
int    counter;            ← int بدون قيمة (فاضي)
list   numbers = [1,2,3];  ← list مع قيم
```

### ✅ قواعد مهمة:
- الجملة **لازم** تنتهي بـ `;` (سيميكولون)
- اسم المتغير (Identifier) لازم يبدأ بحرف
- لو مفيش قيمة، المتغير بيبقى `None` (فاضي)

---

## 2️⃣ Assignment Statement — جملة الإسناد

### في الـ Grammar:

```grm
<AssignStmt> ::= Identifier '='  <Expr> ';'
              |  Identifier '+=' <Expr> ';'
              |  Identifier '-=' <Expr> ';'
              |  Identifier '*=' <Expr> ';'
              |  Identifier '/=' <Expr> ';'
              |  Identifier '++' ';'
              |  Identifier '--' ';'
```

### شرح كل عملية:

| العملية | المعنى | مثال | يعني |
|---------|--------|------|------|
| `=` | تعيين قيمة | `x = 10;` | x تساوي 10 |
| `+=` | جمع وتعيين | `x += 3;` | x = x + 3 |
| `-=` | طرح وتعيين | `x -= 2;` | x = x - 2 |
| `*=` | ضرب وتعيين | `x *= 4;` | x = x * 4 |
| `/=` | قسمة وتعيين | `x /= 2;` | x = x / 2 |
| `++` | زيادة بواحد | `x++;` | x = x + 1 |
| `--` | نقصان بواحد | `x--;` | x = x - 1 |

### أمثلة:

```
age  = 21;       ← تعيين مباشر
gpa += 0.1;      ← gpa = gpa + 0.1
age -= 1;        ← age = age - 1
counter++;       ← counter = counter + 1
score *= 2;      ← score = score * 2
```

### ✅ قاعدة مهمة:
- لازم المتغير **متصرح بيه قبل كده** (مش ممكن تعمل assignment لمتغير مش معرّف)

---

## 3️⃣ If / If-Else Statement — جملة الشرط

### في الـ Grammar:

```grm
<IfStmt> ::= 'if' '(' <Condition> ')' <Block>
          |  'if' '(' <Condition> ')' <Block> 'else' <Block>
          |  'if' '(' <Condition> ')' <Block> 'else' <IfStmt>

<Condition> ::= <Expr> <RelOp> <Expr>
             |  <Expr>

<RelOp> ::= '==' | '!=' | '<' | '>' | '<=' | '>='
```

### شرح الأشكال الثلاثة:

**الشكل الأول — if بدون else:**
```grm
'if' '(' <Condition> ')' <Block>
```
```
if (x > 0) {
    print(x);
}
```
> لو الشرط صح، بينفذ الـ Block. لو غلط، بيتجاوزه.

**الشكل الثاني — if مع else:**
```grm
'if' '(' <Condition> ')' <Block> 'else' <Block>
```
```
if (x > 0) {
    print("positive");
} else {
    print("not positive");
}
```
> لو الشرط صح → Block الأول. لو غلط → Block التاني.

**الشكل الثالث — if مع else if (متسلسل):**
```grm
'if' '(' <Condition> ')' <Block> 'else' <IfStmt>
```
```
if (score >= 90) {
    grade = "A";
} else if (score >= 80) {
    grade = "B";
} else if (score >= 70) {
    grade = "C";
} else {
    grade = "F";
}
```
> لاحظ: `else <IfStmt>` — يعني `else` بتجيب `if` تانية!  
> ده بيسمى **Recursive Rule** — القاعدة بتستدعي نفسها.

### عمليات المقارنة `<RelOp>`:

| العملية | المعنى | مثال |
|---------|--------|------|
| `==` | يساوي | `x == 5` |
| `!=` | لا يساوي | `x != 0` |
| `<` | أصغر من | `x < 10` |
| `>` | أكبر من | `x > 0` |
| `<=` | أصغر من أو يساوي | `x <= 100` |
| `>=` | أكبر من أو يساوي | `score >= 90` |

### ✅ قواعد مهمة:
- الشرط **لازم** يكون بين أقواس `( )`
- الجسم **لازم** يكون بين أقواس `{ }` (ده اللي بنسميه Block)
- `else if` في الحقيقة مش keyword واحدة — هي `else` تم بعدها `if` جديدة

---

## 4️⃣ For Loop — حلقة التكرار

في اللغة دي فيه **3 أشكال** للـ for loop:

---

### 🔁 الشكل الأول — Classic For

```grm
<ForStmt> ::= 'for' '(' <ForInit> ';' <Condition> ';' <ForUpdate> ')' <Block>

<ForInit>   ::= <Type> Identifier '=' <Expr>
             |  Identifier '=' <Expr>
             |

<ForUpdate> ::= Identifier '++'
             |  Identifier '--'
             |  Identifier '+=' <Expr>
             |  Identifier '-=' <Expr>
```

**المكونات:**

| الجزء | المعنى | مثال |
|-------|--------|------|
| `<ForInit>` | التهيئة — بتحصل **مرة واحدة** في البداية | `int i = 0` |
| `<Condition>` | الشرط — بيتفحص **قبل كل دورة** | `i < 10` |
| `<ForUpdate>` | التحديث — بيحصل **بعد كل دورة** | `i++` |
| `<Block>` | الجسم — الكود اللي بيتنفذ في كل دورة | `{ sum += i; }` |

**مثال:**
```
for (int i = 1; i <= 5; i++) {
    sum += i;
}
```

**ترتيب التنفيذ:**
```
1. ForInit:   int i = 1        ← مرة واحدة بس
2. Condition: i <= 5  → صح؟   ← لو صح كمّل، لو غلط وقف
3. Block:     sum += i
4. ForUpdate: i++
5. ارجع للخطوة 2
```

**الـ ForInit ممكن يكون فاضي:**
```
int i = 0;
for (; i < 5; i++) {   ← Init فاضية
    print(i);
}
```

---

### 🔁 الشكل الثاني — For-Each (Bonus)

```grm
<ForEachStmt> ::= 'for' '(' <Type> Identifier 'in' Identifier ')' <Block>
```

**المكونات:**

| الجزء | المعنى |
|-------|--------|
| `<Type>` | نوع العنصر في المجموعة |
| `Identifier` الأول | اسم المتغير اللي بياخد قيمة كل عنصر |
| `'in'` | keyword ثابتة |
| `Identifier` الثاني | اسم المجموعة (List) |

**مثال:**
```
list numbers = [10, 20, 30, 40, 50];

for (int item in numbers) {
    print("item:", item);
}
```

**ترتيب التنفيذ:**
```
دورة 1: item = 10  ← بيطبع "item: 10"
دورة 2: item = 20  ← بيطبع "item: 20"
دورة 3: item = 30  ← بيطبع "item: 30"
... وهكذا
```

> 💡 **الفرق عن Classic For:** مش محتاج تعرف عدد العناصر — بيمشي على كل العناصر تلقائياً.

---

### 🔁 الشكل الثالث — For-Range (Bonus)

```grm
<ForRangeStmt> ::= 'for' '(' Identifier '=' <Expr> 'to' <Expr> ')' <Block>
                |  'for' '(' Identifier '=' <Expr> 'to' <Expr> 'step' <Expr> ')' <Block>
```

**الشكل بدون step:**
```
for (i = 1 to 5) {
    print(i);
}
```
النتيجة: `1  2  3  4  5`

**الشكل مع step (الخطوة):**
```
for (i = 1 to 9 step 2) {
    print(i);
}
```
النتيجة: `1  3  5  7  9`

**شرح الـ step:**
- `step 2` يعني كل مرة زيد 2
- `step 5` يعني كل مرة زيد 5
- لو مفيش step، الافتراضي هو 1

---

### مقارنة بين الأشكال الثلاثة:

| | Classic For | For-Each | For-Range |
|--|-------------|----------|-----------|
| **الاستخدام** | لما عارف عدد التكرارات | لما عندك مجموعة (List) | لما عندك نطاق أرقام |
| **مثال** | `for (int i=0; i<5; i++)` | `for (int x in myList)` | `for (i=1 to 10 step 2)` |
| **الخطوة** | بتحددها في ForUpdate | مش موجودة | بـ `step` |

---

## 5️⃣ Method Declaration & Calling — التوابع

### الإعلان عن الدالة:

```grm
<MethodDecl> ::= <Type> Identifier '(' <ParamList> ')' <Block>

<ParamList>  ::= <Param>
              |  <ParamList> ',' <Param>
              |

<Param>      ::= <Type> Identifier
```

**شرح القاعدة:**

```
<Type>        ← نوع القيمة اللي الدالة بترجعها
Identifier    ← اسم الدالة
'('           ← فتح قوس البارامترات
<ParamList>   ← قائمة البارامترات (ممكن تكون فاضية)
')'           ← إغلاق القوس
<Block>       ← جسم الدالة (الكود)
```

**الـ ParamList بتشتغل إزاي؟**
```grm
<ParamList> ::= <Param>                     ← بارامتر واحد
             |  <ParamList> ',' <Param>     ← أكتر من بارامتر (بفاصلة)
             |                              ← مفيش بارامترات (فاضي)
```

ده بيسمى **Left Recursive Rule** — القاعدة بتستدعي نفسها من الشمال.  
بيسمح بـ: `int a` أو `int a, float b` أو `int a, float b, string c` ... إلخ

### استدعاء الدالة:

```grm
<MethodCallStmt> ::= Identifier '(' <ArgList> ')' ';'

<ArgList> ::= <Expr>
           |  <ArgList> ',' <Expr>
           |
```

**الفرق بين Parameter و Argument:**

| | Parameter | Argument |
|--|-----------|----------|
| **تعريف** | المتغير في تعريف الدالة | القيمة اللي بتبعتها للدالة |
| **مثال** | `int add(int a, int b)` | `add(3, 4)` |
| | a و b هم Parameters | 3 و 4 هم Arguments |

### Return Statement:

```grm
<ReturnStmt> ::= 'return' <Expr> ';'
              |  'return' ';'
```

- `return <Expr>;` — بترجع قيمة (للدوال اللي نوعها مش `void`)
- `return;` — بتوقف الدالة من غير ما ترجع قيمة (للدوال `void`)

### أمثلة كاملة:

```
// دالة بتجمع عددين وترجع النتيجة
int add(int a, int b) {
    return a + b;
}

// دالة recursive (بتستدعي نفسها)
int factorial(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * factorial(n - 1);
}

// دالة void (مش بترجع حاجة)
void greet(string who) {
    print("Hello,", who);
}

// دالة بتاخد float وترجع float
float computeGPA(float base, float bonus) {
    float result = base + bonus;
    return result;
}

// استدعاء الدوال:
int total = add(10, 32);
greet("Bob");
int fact5 = factorial(5);
```

### ✅ قواعد مهمة:
- الدالة لازم تتعرف **قبل** ما تتاستدعى
- لو النوع `void`، ماتستخدمش `return <Expr>`
- عدد الـ Arguments لازم يطابق عدد الـ Parameters

---

## 6️⃣ Expressions — التعبيرات الحسابية

### في الـ Grammar:

```grm
<Expr>   ::= <Expr> '+' <Term>
          |  <Expr> '-' <Term>
          |  <Term>

<Term>   ::= <Term> '*' <Factor>
          |  <Term> '/' <Factor>
          |  <Term> '%' <Factor>
          |  <Factor>

<Factor> ::= '(' <Expr> ')'
          |  Identifier '(' <ArgList> ')'
          |  Identifier
          |  IntLiteral
          |  FloatLiteral
          |  StringLiteral
          |  BoolLiteral
          |  '-' <Factor>
```

### ليه 3 مستويات (Expr, Term, Factor)؟

ده اللي بيحدد **أولوية العمليات (Operator Precedence)**!

```
<Factor>  ← أعلى أولوية (التقييم بيبدأ من هنا)
<Term>    ← * و / و % — أولوية متوسطة
<Expr>    ← + و - — أولوية منخفضة
```

**مثال عملي:**
```
2 + 3 * 4
```
- بدون أولوية: `(2 + 3) * 4 = 20` ← غلط!
- بالأولوية الصح: `2 + (3 * 4) = 14` ← صح!

الـ Grammar بيضمن ده تلقائياً لأن `*` في `<Term>` وهو بيُطبَّق قبل `+` في `<Expr>`.

### `<Factor>` بالتفصيل:

| Production | المعنى | مثال |
|------------|--------|------|
| `'(' <Expr> ')'` | تعبير بين قوسين | `(x + 2)` |
| `Identifier '(' <ArgList> ')'` | استدعاء دالة كجزء من تعبير | `add(1, 2)` |
| `Identifier` | متغير | `x`, `age` |
| `IntLiteral` | رقم صحيح | `42` |
| `FloatLiteral` | رقم عشري | `3.14` |
| `StringLiteral` | نص | `"hello"` |
| `BoolLiteral` | قيمة منطقية | `true` |
| `'-' <Factor>` | سالب أحادي | `-x`, `-5` |

### مثال تتبع التعبير:

```
a + b * 2 - 1
```

الـ Parser بيحللها هكذا:
```
<Expr>
├── <Expr>
│   ├── <Expr>
│   │   └── <Term> → <Factor> → a
│   ├── '+'
│   └── <Term>
│       ├── <Term> → <Factor> → b
│       ├── '*'
│       └── <Factor> → 2
├── '-'
└── <Term> → <Factor> → 1
```

---

## 7️⃣ Block — الكتلة البرمجية

```grm
<Block> ::= '{' <StmtList> '}'
```

**ببساطة:** الـ Block هو **أي مجموعة جمل بين `{` و `}`**

```
{
    int x = 5;
    x += 1;
    print(x);
}
```

### أهمية الـ Block:
- بيُستخدم في if, else, for, while, method
- بيعمل **Scope** خاص — المتغيرات المعرّفة جوه الـ Block مش متاحة برّاه
- ممكن يكون فاضي: `{ }` — لو `<StmtList>` فاضية

---

## 🔧 كيف يعمل الـ Interpreter؟

الـ interpreter في `interpreter.py` بيمر بـ 3 مراحل:

### المرحلة 1: Lexer (الـ Tokenizer)

```
الكود المكتوب:   int x = 5 + 3 ;
                  ↓
الـ Tokens:     [INT] [ID:x] [=] [INT:5] [+] [INT:3] [;]
```

- بياخد الكود كنص ويقسمه لوحدات (Tokens)
- كل Token ليه نوع (Kind) وقيمة (Value)
- بيتجاهل المسافات والتعليقات

### المرحلة 2: Parser (الـ محلل)

```
الـ Tokens:  [INT] [ID:x] [=] [INT:5] [+] [INT:3] [;]
               ↓
الـ AST:    ('decl', 'int', 'x', ('binop', 'PLUS', ('int_lit', 5), ('int_lit', 3)))
```

- بياخد الـ Tokens ويبني **Abstract Syntax Tree (AST)**
- الـ AST هو شجرة بتمثل بنية الكود
- بيطبق قواعد الـ Grammar

### المرحلة 3: Interpreter (المنفذ)

```
الـ AST: ('decl', 'int', 'x', ('binop', 'PLUS', 5, 3))
           ↓
ينفذ:    x = 5 + 3 = 8
           ↓
بيحفظ:   x → 8 في الـ Environment
```

- بيمشي على الـ AST ويُنفذ كل عقدة
- بيحتفظ بالمتغيرات في **Environment** (جدول متغيرات)

### الـ Environment (بيئة التنفيذ):

```
Global Environment:
  age    → 21
  gpa    → 3.75
  name   → "Alice"
  
  Function add:
    Local Environment:
      a → 10
      b → 32
```

- كل Block بيعمل Environment جديد
- لو المتغير مش موجود في الـ Environment الحالي، بيدور في الـ Parent

---

## 📝 ملخص سريع للمراجعة

### جدول الـ Grammar Rules:

| القاعدة | الشكل | مثال |
|---------|-------|------|
| **Declaration** | `Type ID;` أو `Type ID = Expr;` | `int x = 5;` |
| **Assignment** | `ID op Expr;` | `x += 3;` |
| **If** | `if (Cond) { }` | `if (x > 0) { }` |
| **If-Else** | `if (Cond) { } else { }` | `if ... else ...` |
| **Else-If** | `if (Cond) { } else if (Cond) { }` | سلسلة شروط |
| **Classic For** | `for (Init; Cond; Update) { }` | `for (int i=0; i<5; i++)` |
| **For-Each** | `for (Type ID in List) { }` | `for (int x in nums)` |
| **For-Range** | `for (ID = start to end step n) { }` | `for (i=1 to 10 step 2)` |
| **Method Decl** | `Type Name(Params) { }` | `int add(int a, int b)` |
| **Method Call** | `Name(Args);` | `add(3, 4);` |
| **Return** | `return Expr;` | `return x + 1;` |

### الرموز المهمة في الـ Grammar:

| الرمز | المعنى |
|-------|--------|
| `::=` | يُعرَّف بـ |
| `\|` | أو (بديل) |
| `*` | صفر أو أكثر |
| `+` | واحد أو أكثر |
| `?` | صفر أو واحد (اختياري) |
| `<Name>` | Non-Terminal (قاعدة مركبة) |
| `'word'` | Terminal (كلمة ثابتة) |
| `{ }` | مجموعة حروف |
| `[ ]` | حرف واحد من المجموعة |

### أسئلة متوقعة وإجاباتها:

**س: ما الفرق بين Terminal و Non-Terminal؟**  
ج: الـ Terminal هو وحدة أساسية مثل `int` أو `;` لا تتجزأ أكثر. الـ Non-Terminal هو قاعدة مركبة مثل `<Expr>` تتكون من Terminals أو Non-Terminals أخرى.

**س: ما هو الـ Start Symbol؟**  
ج: هو القاعدة التي يبدأ منها التحليل — في لغتنا هو `<Program>`.

**س: ما معنى `::=`؟**  
ج: يعني "يُعرَّف بـ" أو "يتكون من".

**س: لماذا نستخدم 3 مستويات (Expr, Term, Factor)؟**  
ج: لتطبيق أولوية العمليات الحسابية — الضرب والقسمة لهم أولوية أعلى من الجمع والطرح.

**س: ما الفرق بين For-Each و For-Range؟**  
ج: For-Each يمشي على عناصر مجموعة (List)، أما For-Range فيمشي على نطاق أرقام من قيمة لقيمة مع خطوة محددة.

**س: ما هو الـ Recursive Rule؟**  
ج: قاعدة تستدعي نفسها مثل `<StmtList> ::= <Stmt> <StmtList>` — وهذا يسمح بتكرار غير محدد.

---

## 🚀 كيف تشغل البرنامج

```bash
# تشغيل الملف التجريبي
python interpreter.py sample.lang

# تشغيل ملفك الخاص
python interpreter.py myprogram.lang
```

**المخرجات المتوقعة:**
```
Grade for 85 -> B
--- Classic for ---
Sum 1..5 = 15
--- For-range (step 2) ---
1  3  5  7  9
--- For-each ---
item: 10  20  30  40  50
add(10, 32) = 42
factorial(5) = 120
Hello, Bob
computeGPA(3.5, 0.25) = 3.75
counter after ++ = 1
```

---

> 📌 **نصيحة أخيرة:** لو اتسألت عن أي قاعدة، اشرحها بمثال — المثال دايماً أوضح من التعريف.  
> حظ موفق في الامتحان! 🎯
