---
title: "9 结构"
description: 
date: 2026-12-15T13:16:09+08:00
slug: pta/9
categories:
    - pta
tags:
# comments: true
# draft: true
math: true
build:
    list: always    # Change to "never" to hide the page from the list
---
## 6-2 按等级统计学生成绩

本题要求实现一个根据学生成绩设置其等级，并统计不及格人数的简单函数。

**函数接口定义**：  
```c
int set_grade( struct student *p, int n );
```

其中 `p` 是指向学生信息的结构体数组的指针，该结构体的定义为：

```c
struct student{
    int num;
    char name[20];
    int score;
    char grade;
};
```

`n` 是数组元素个数。学号 `num`、姓名 `name` 和成绩 `score` 均是已经存储好的。`set_grade` 函数需要根据学生的成绩 `score` 设置其等级 `grade`。等级设置：85－100为A，70－84为B，60－69为C，0－59为D。同时，`set_grade` 还需要返回不及格的人数。

**输入样例**：  
```c
10
31001 annie 85
31002 bonny 75
31003 carol 70
31004 dan 84
31005 susan 90
31006 paul 69
31007 pam 60
31008 apple 50
31009 nancy 100
31010 bob 78
```

**输出样例**：  
```c
The count for failed (<60): 1
The grades:
31001 annie A
31002 bonny B
31003 carol B
31004 dan B
31005 susan A
31006 paul C
31007 pam C
31008 apple D
31009 nancy A
31010 bob B
```

**解析**：  
先看函数接口定义：
* `int set_grade( struct student *p, int n );`

`p` 是指向 `struct student` 数组的指针，`n` 是元素个数。本章是结构体和指针，所以这里的关键动作是：**通过结构体指针访问成员**——`p[i]` 本身就是一个结构体（相当于 `*(p + i)`），所以 `p[i].score` 就是第 i 个学生的成绩，等价于 `(p + i)->score`。返回值是 `int`，要带回去不及格的人数，所以这个函数要一次干两件事：给每个学生的 `grade` 赋值，顺便数出不及格的人数。

再看题目要求，来确定我们需要如何处理：
* `set_grade` 函数需要根据学生的成绩 `score` 设置其等级 `grade`。等级设置：85－100为A，70－84为B，60－69为C，0－59为D。同时，`set_grade` 还需要返回不及格的人数。

四个区间用 `else if` 串起来，判断条件只写每段的**下限**：
```c
int result = 0;                 #统计不及格人数
for(int i = 0;i < n;i++){       #p[i]是第i个学生的结构体
    if(p[i].score >= 85){
        p[i].grade = 'A';
    }else if(p[i].score >= 70){
        p[i].grade = 'B';
    }else if(p[i].score >= 60){
        p[i].grade = 'C';
    }else{
        p[i].grade = 'D';
        result ++;
    }
}
return result;
```
为什么条件里看不到 84、69 这些**上限**：因为 `else if` 的顺序已经替你排好了——能进到第二段的分数必然小于 85，进到第三段的必然小于 70，区间上界被隐含在判断顺序里。如果把它们拆成四个并列的 `if`，85 分就会同时命中 A 和 B 两段。注意 70 分整归 B、69 分才落 C，分界线卡在下限上：第三段条件是 `>= 60`，最后的 `else` 里剩下的全是 59 及以下，正好就是 D 和不及格人数的来源。

`grade` 是 `char` 类型，赋的是单引号字符 `'A'`，别写成双引号字符串。

最后对照样例确认：
* 10 个学生，输出 `The count for failed (<60): 1` 和 A B B B A C C D A B 的等级列。

逐个代：85→A、75→B、70→B、69→C、50→D 且计数加一——只有 apple 不及格，`result` 等于 1 ✓ 其中 70 和 69 分属两段，正是 `else if` 顺序的功劳。

**完整代码**：
```c
int set_grade( struct student *p, int n ){
    int result = 0;
    for(int i = 0;i < n;i++){
        if(p[i].score >= 85){
            p[i].grade = 'A';
        }else if(p[i].score >= 70){
            p[i].grade = 'B';
        }else if(p[i].score >= 60){
            p[i].grade = 'C';
        }else{
            p[i].grade = 'D';
            result ++;
        }
    }
    return result;
}
```

## 7-1 计算职工工资

给定N个职员的信息，包括姓名、基本工资、浮动工资和支出，要求编写程序顺序输出每位职员的姓名和实发工资（实发工资=基本工资+浮动工资-支出）。

**输入格式**：  
输入在一行中给出正整数N。随后N行，每行给出一位职员的信息，格式为“姓名 基本工资 浮动工资 支出”，中间以空格分隔。其中“姓名”为长度小于10的不包含空白字符的非空字符串，其他输入、输出保证在单精度范围内。

**输出格式**：  
按照输入顺序，每行输出一位职员的姓名和实发工资，间隔一个空格，工资保留2位小数。

**输入样例**：  
```c
3
zhao 240 400 75
qian 360 120 50
zhou 560 150 80
```

**输出样例**：  
```c
zhao 565.00
qian 430.00
zhou 630.00
```

**解析**：  
先看输入格式：
* 输入在一行中给出正整数N。随后N行，每行给出一位职员的信息，格式为“姓名 基本工资 浮动工资 支出”，中间以空格分隔。

字段之间用空格分隔、姓名是**不含空白字符**的非空字符串，所以一条记录用一次 `scanf("%s %f %f %f")` 就能读全：`%s` 遇到空白自动停，正好把姓名切出来；后面三个数是**单精度**范围内的实数，用 `float` 对应。姓名“长度小于10”，`char name[10]` 装得下（9 个字符加 `'\0'`）：
```c
char name[10];
float base, move, out;
scanf("%s %f %f %f", name, &base, &move, &out);
```
`name` 是数组名、本身就是地址，不用加 `&`；三个 `float` 变量必须都带 `&`。

再看题目要求，来确定我们需要如何处理：
* 要求编写程序顺序输出每位职员的姓名和实发工资（实发工资=基本工资+浮动工资-支出）。

实发工资就是三项的加减：`base + move - out`。每个职员只有四个字段，算完就输出，信息不需要留到后面用——所以**不用数组、不存数据，边读边算**，一个人一个循环：
```c
for(int i = 0;i < n;i++){
    scanf(...);
    printf("%s %.2f\n", name, base + move - out);
}
```
计算直接写进 `printf` 的参数里，连中间变量都省了。

最后看输出格式：
* 按照输入顺序，每行输出一位职员的姓名和实发工资，间隔一个空格，工资保留2位小数。

保留 2 位小数用 `%.2f`（自带四舍五入），姓名和工资之间的空格直接写进格式串。

样例验证：`zhao` 240 + 400 − 75 = 565.00，`qian` 360 + 120 − 50 = 430.00，`zhou` 560 + 150 − 80 = 630.00，逐行输出 ✓

**完整代码**：
```c
#include <stdio.h>
int main(){
    int n;
    scanf("%d", &n);
    for(int i = 0;i < n;i++){
        char name[10];
        float base, move, out;
        scanf("%s %f %f %f", name, &base, &move, &out);
        printf("%s %.2f\n", name, base + move - out);
    }
}
```

## 7-3 计算平均成绩

给定N个学生的基本信息，包括学号（由5个数字组成的字符串）、姓名（长度小于10的不包含空白字符的非空字符串）和成绩（[0,100]区间内的整数），要求计算他们的平均成绩，并顺序输出平均线以下的学生名单。

**输入格式**：  
输入在一行中给出正整数N（\(\le\)10）。随后N行，每行给出一位学生的信息，格式为“学号 姓名 成绩”，中间以空格分隔。

**输出格式**：  
首先在一行中输出平均成绩，保留2位小数。然后按照输入顺序，每行输出一位平均线以下的学生的姓名和学号，间隔一个空格。

**输入样例**：  
```c
5
00001 zhang 70
00002 wang 80
00003 qian 90
10001 li 100
21987 chen 60
```

**输出样例**：  
```c
80.00
zhang 00001
chen 21987
```

**解析**：  
先看输入格式：
* 输入在一行中给出正整数N（\(\le\)10）。随后N行，每行给出一位学生的信息，格式为“学号 姓名 成绩”，中间以空格分隔。

信息是“一条记录多个字段”，正好用**结构体数组**装：N 不超过 10，数组开 10 个。这里最要紧的一个决定是**学号按字符串存**——学号是“由 5 个数字组成的字符串”，样例里有 `00001` 这种前导零；如果用 `int` 读，`00001` 变成 1，输出时零就丢了。所以 `num` 定义成 `char[6]`（5 个字符加 `'\0'`），让 `scanf("%s")` 原样保住每一位：
```c
struct student{
    char num[6], name[10];
    int score;
};
struct student stu[10];
```

再看题目要求，来确定我们需要如何处理：
* 要求计算他们的平均成绩，并顺序输出平均线以下的学生名单。

平均成绩要**全部读完**才算得出来，而名单又要求“按照输入顺序”输出——这题没法像上一题那样边读边输出，必须把所有信息先存进结构体数组，算完平均分再回头扫一遍。好在读入时可以顺手累加总分：
```c
int n, totalScore = 0;
scanf("%d", &n);
for(int i = 0;i < n;i++){
    scanf("%s %s %d", stu[i].num, stu[i].name, &stu[i].score);
    totalScore += stu[i].score;    #读一个加一个
}
double avgScore = totalScore / (double)n;
```
`totalScore` 和 `n` 都是 `int`，直接写 `totalScore / n` 是整除，小数部分会被舍掉，所以要 `(double)n` 强制转成实数除法。

最后看输出格式：
* 首先在一行中输出平均成绩，保留2位小数。然后按照输入顺序，每行输出一位平均线以下的学生的姓名和学号，间隔一个空格。

两件事：先打平均分，再按输入顺序扫一遍数组，成绩低于平均线的把**姓名和学号**打出来。注意这个顺序和输入相反（输入是学号在前）：
```c
printf("%.2f\n", avgScore);
for(int i = 0;i < n;i++){
    if(stu[i].score < avgScore){
        printf("%s %s\n", stu[i].name, stu[i].num);
    }
}
```

样例验证：总分 70 + 80 + 90 + 100 + 60 = 400，平均 80.00；低于 80.00 的只有 zhang（70）和 chen（60），按输入顺序输出 `zhang 00001`、`chen 21987` ✓ `00001` 的前导零原样保留，正是开头坚持用字符串存学号的原因。

**完整代码**：
```c
#include <stdio.h>
struct student{
    char num[6], name[10];
    int score;
};
int main(){
    int n, totalScore = 0;
    struct student stu[10];
    scanf("%d", &n);
    for(int i = 0;i < n;i++){
        scanf("%s %s %d", stu[i].num, stu[i].name, &stu[i].score);
        totalScore += stu[i].score;
    }
    double avgScore = totalScore / (double)n;
    printf("%.2f\n", avgScore);
    for(int i = 0;i < n;i++){
        if(stu[i].score < avgScore){
            printf("%s %s\n", stu[i].name, stu[i].num);
        }
    }
}
```

## 7-4 查找书籍

给定n本书的名称和定价，本题要求编写程序，查找并输出其中定价最高和最低的书的名称和定价。

**输入格式**：  
输入第一行给出正整数n（\( < \)10），随后给出n本书的信息。每本书在一行中给出书名，即长度不超过30的字符串，随后一行中给出正实数价格。题目保证没有同样价格的书。

**输出格式**：  
在一行中按照“价格, 书名”的格式先后输出价格最高和最低的书。价格保留2位小数。

**输入样例**：  
```c
3
Programming in C
21.5
Programming in VB
18.5
Programming in Delphi
25.0
```

**输出样例**：  
```c
25.00, Programming in Delphi
18.50, Programming in VB
```

**解析**：  
先看输入格式：
* 每本书在一行中给出书名，即长度不超过30的字符串，随后一行中给出正实数价格。

书名**带空格**（样例里的 `Programming in C`），`scanf("%s")` 读到空格就停，读整行得用 `gets()`。`scanf` 和 `gets` 混用最容易栽在换行符上：`scanf` 读完数字后行尾的 `\n` 还留在输入缓冲区里，下一个 `gets()` 会先读到空行。这里用了一个惯用技巧——把换行写进格式串：
```c
scanf("%d\n", &n);
gets(books[i].name);
scanf("%lf\n", &books[i].price);
```
格式串里的 `\n` 是**空白指令**：它会吞掉数字后面所有的空白字符（换行、空格都要吞），一直找到下一个非空白字符为止，然后把流停在那个字符上。于是读完 `21.5` 之后，流正好停在下一本书名的第一个字符 `P` 上，`gets` 读到的就是完整书名。

再看题目要求，来确定我们需要如何处理：
* 查找并输出其中定价最高和最低的书的名称和定价。

一种做法是全部存进数组再扫两遍求最大最小。这里用的是更省的写法：拿 `max`、`min` 两个结构体变量当“当前的冠军”，每读一本就比一次价格。这里用到了本章的关键性质——**结构体变量可以整体赋值**：`min = books[i]` 是逐字段拷贝，连里面的 `char name[31]` 数组一起复制过去（单独的数组名不能赋值，但包在结构体里就可以）：
```c
struct book max, min;
for(int i = 0;i < n;i++){
    ...
    if(!i){                  #第一本，直接当初始冠军
        min = books[i];
        max = books[i];
    }else{
        if(books[i].price < min.price){
            min = books[i];
        }
        if(books[i].price > max.price){
            max = books[i];
        }
    }
}
```
`if(!i)` 是在 `i == 0` 时成立——第一本书没有比较对象，直接把最高和最低都设成它，从第二本开始才有得比。题目保证没有同样价格的书，所以不用考虑并列的情况。

最后看输出格式：
* 在一行中按照“价格, 书名”的格式先后输出价格最高和最低的书。价格保留2位小数。

**先输出最高的，再输出最低的**，顺序不能反；逗号后面有一个空格，写进格式串：
```c
printf("%.2f, %s\n", max.price, max.name);
printf("%.2f, %s", min.price, min.name);
```

样例验证：三本 21.5 / 18.5 / 25.0，最高的是 Delphi 25.00，最低的是 VB 18.50，按“最高在前”的顺序输出 ✓

**完整代码**：
```c
#include <stdio.h>
struct book{
    char name[31];
    double price;
};
int main(){
    int n;
    struct book books[10];
    scanf("%d\n", &n);
    struct book max, min;
    for(int i = 0;i < n;i++){
        gets(books[i].name);
        scanf("%lf\n", &books[i].price);
        if(!i){
            min = books[i];
            max = books[i];
        }else{
            if(books[i].price < min.price){
                min = books[i];
            }
            if(books[i].price > max.price){
                max = books[i];
            }
        }
    }
    printf("%.2f, %s\n", max.price, max.name);
    printf("%.2f, %s", min.price, min.name);
   
}
```
