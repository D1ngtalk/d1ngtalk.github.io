---
title: "8.2 指针与字符串"
description: 
date: 2026-12-07T11:05:00+08:00
slug: pta/8-2
categories:
    - pta
tags:
# comments: true
# draft: true
math: true
build:
    list: always    # Change to "never" to hide the page from the list
---
## 6-1 使用函数实现字符串部分复制

本题要求编写函数，将输入字符串t中从第m个字符开始的全部字符复制到字符串s中。

**函数接口定义**：  
```c
void strmcpy( char *t, int m, char *s );
```
函数 `strmcpy` 将输入字符串 `char *t` 中从第 `m` 个字符开始的全部字符复制到字符串 `char *s` 中。若 `m` 超过输入字符串的长度，则结果字符串应为空串。

**输入样例**：
```c
7
happy new year
```
**输出样例**：
```c
new year
```
**解析**：  
先看函数接口定义：
* `void strmcpy( char *t, int m, char *s );`

三个参数的分工很明确：`t` 是源字符串，`m` 是起始位置（从 1 开始数），`s` 用来存放结果。函数没有返回值，结果直接写进 `s` 里，所以只要让 `s` 成为一个合法的字符串就行。

再看题目要求，来确定我们需要如何处理：
* 将输入字符串t中从第m个字符开始的全部字符复制到字符串s中。

关键是“第 m 个字符”在哪儿：C 语言的下标从 0 开始，所以第 `m` 个字符就是 `t[m-1]`。要复制的是从它开始的一整段，那就让一个指针指向这个位置，再用 `strcpy` 把后面整段搬过去：
```c
void strmcpy( char *t, int m, char *s ){
    char *p = t + m - 1;    #p指向第m个字符
    strcpy(s, p);           #从p开始整段复制到s
}
```
之所以不用自己写循环，是因为字符串以 `'\0'` 结尾，而 `strcpy` 会一直复制到 `'\0'` 为止（连 `'\0'` 一起复制），正好就是“从第 m 个字符开始的全部字符”。

最后对照样例确认一下：
* 输入 `7` 和 `happy new year`。

`t = "happy new year"`，`h a p p y 空格 n ...`，第 7 个字符是 `n`，从它开始复制正好得到 `new year` ✓

题目里还有一句“若 m 超过输入字符串的长度，则结果字符串应为空串”。上面的写法没有处理这种情况——这时 `p` 会指到 `'\0'` 的后面，那里已经不是一个字符串了。想更稳妥的话，可以先把边界判断补上：
```c
if(m > strlen(t)){
    s[0] = '\0';        #超出长度，结果置为空串
    return;
}
```

**完整代码**：
```c
void strmcpy( char *t, int m, char *s ){
    char *p = t + m - 1;
    strcpy(s, p);
}
```

## 6-2 删除字符

本题要求实现一个删除字符串中的指定字符的简单函数。

**函数接口定义**：  
```c
void delchar( char *str, char c );
```
其中 `char *str` 是传入的字符串，`c` 是待删除的字符。函数 `delchar` 的功能是将字符串 `str` 中出现的所有 `c` 字符删除。

**输入样例**：
```c
a
happy new year
```
**输出样例**：
```c
hppy new yer
```
**解析**：  
先看函数接口定义：
* `void delchar( char *str, char c );`

`str` 是传入的字符串，而且要在**原地**改掉它（题目要的是“删除”，不是返回一个新串）；`c` 只是按值传进来的一个字符。函数没有返回值。

再看题目要求，来确定我们需要如何处理：
* 将字符串 `str` 中出现的所有 `c` 字符删除。

删除的做法：从左往右扫，一旦发现 `str[i] == c`，就把这一位“填掉”——把后面的字符整体往左挪一格，让后一个盖住前一个。挪的时候连结尾的 `'\0'` 一起挪，字符串就自然变短了：
```c
for(int j = i;j < strlen(str);j++){
    str[j] = str[j + 1];    #后一个字符覆盖前一个
}
```
`j` 一直走到 `strlen(str) - 1`，最后一次执行的是 `str[strlen-1] = str[strlen]`，也就是把 `'\0'` 挪上来封口 ✓

挪完还有一步很关键：原来 `i+1` 位置的字符现在被移到了 `i`，如果它也是 `c`，就得再删一次。所以挪完要让 `i` 退回一格，配合循环里的 `i++`，正好停在原地重新判断：
```c
if(str[i] == c){
    ... 左移 ...
    i -= 1;
}
```
少了这一步，像 `"aaa"` 删 `'a'` 这种情况，紧挨着的第二个 `a` 就会被漏掉。

合起来就是：
```c
void delchar( char *str, char c ){
    for(int i = 0;i < strlen(str);i++){
        if(str[i] == c){
            for(int j = i;j < strlen(str);j++){
                str[j] = str[j + 1];
            }
            i -= 1;
        }
    }
}
```
每次循环都会重新调用一次 `strlen`，字符串很长时会慢一些（大致 O(n²)），但本题最多 20 个字符，完全不用担心。

最后对照样例：
* 待删字符 `a`，字符串 `happy new year`。

扫一遍，把 `happy` 里的 `a` 和 `year` 里的 `a` 都删掉，得到 `hppy new yer` ✓

**完整代码**：
```c
void delchar( char *str, char c ){
    for(int i = 0;i < strlen(str);i++){
        if(str[i] == c){
            for(int j = i;j < strlen(str);j++){
                str[j] = str[j + 1];
            }
            i -= 1;
        }
    }
}
```

## 6-3 字符串的连接

本题要求实现一个函数，将两个字符串连接起来。

**函数接口定义**：  
```c
char *str_cat( char *s, char *t );
```
函数 `str_cat` 应将字符串 `t` 复制到字符串 `s` 的末端，并且返回字符串 `s` 的首地址。

**输入样例**：
```c
abc
def
```
**输出样例**：
```c
abcdef
abcdef
```
**解析**：  
先看函数接口定义：
* `char *str_cat( char *s, char *t );`

注意返回值是 `char *` 而不是 `void`——函数最后一定要 `return` 一个地址，而且题目明确要求返回 `s` 的首地址。两个参数都是指针：`s` 是目标串（要变长），`t` 是接在后面的串。

再看题目要求，来确定我们需要如何处理：
* 将字符串 t 复制到字符串 s 的末端，并且返回字符串 s 的首地址。

“复制到末端”就是接在 `s` 已有内容的后面。`s` 的末尾在哪儿？`s` 的长度是 `strlen(s)`，那么 `s[strlen(s)]` 正好是结尾的 `'\0'`，也就是可以往下写的位置：
```c
char *p = s + strlen(s);   #p指向s末尾的'\0'
strcpy(p, t);              #把t拷到p，覆盖掉原来的'\0'
```
`strcpy` 会把 `t` 连同它自己的 `'\0'` 一起拷过来，正好补上 `s` 原来的 `'\0'` 的位置，于是 `s` 就变成了“原内容 + t”。

最后按接口要求返回首地址：
```c
return s;
```
`p` 虽然也是指向 `s` 内部的指针，但题目要的是**首地址**，直接返回 `s` 最清楚。

合起来：
```c
char *str_cat( char *s, char *t ){
    char *p = s + strlen(s);
    strcpy(p, t);
    return s;
}
```

最后对照样例：
* `str1 = "abc"`，`str2 = "def"`。

`strlen(s) = 3`，`p` 指向 `abc` 后面那个 `'\0'`；`strcpy` 把 `def` 拷过去，`s` 变成 `abcdef`；返回 `s`。裁判程序分别打印返回值和 `str1`，两行都是 `abcdef` ✓

**完整代码**：
```c
char *str_cat( char *s, char *t ){
    char *p = s + strlen(s);
    strcpy(p, t);
    return s;
}
```

## 7-1 找最小的字符串

本题要求编写程序，针对输入的N个字符串，输出其中最小的字符串。

**输入格式**：  
输入第一行给出正整数N；随后N行，每行给出一个长度小于80的非空字符串，其中不会出现换行符，空格，制表符。

**输出格式**：  
在一行中用以下格式输出最小的字符串：
```c
Min is: 最小字符串
```
**输入样例**：
```c
5
Li
Wang
Zha
Jin
Xian
```
**输出样例**：
```c
Min is: Jin
```
**解析**：  
先看输入格式：
* 输入第一行给出正整数N；随后N行，每行给出一个长度小于80的非空字符串，其中不会出现换行符，空格，制表符。

“不会出现空格、制表符”这句很关键：说明每个字符串内部都是连续的，可以放心用 `scanf("%s", ...)` 一个词一个词地读，不必像前面几题那样用 `getchar()` 读整行。

长度小于 80，所以每个字符串开 80 个字符的数组就够（最长的 79 个字符 + 结束符）。而 N 个字符串并不需要全部存下来——只要边读边比，留一个“目前为止最小的”就够：
```c
char result[80] = {};
scanf("%s", result);        #先把第一个读进来，当作最小值
for(int i = 1;i < n;i++){   #剩下的n-1个挨个比
    char temp[80];
    scanf("%s", temp);
}
```
循环从 `i = 1` 开始，因为第一个已经读进 `result` 了。

再看题目要求，来确定我们需要如何处理：
* 针对输入的N个字符串，输出其中最小的字符串。

“最小”指的是字典序最小，C 里正好有 `strcmp`：它比较两个字符串首个不同字符的 ASCII 码，返回负数就说明前面那个更小。所以每读到一个新字符串，和 `result` 比一下，更小就替换：
```c
if(strcmp(temp, result) < 0){
    strcpy(result, temp);   #把更小的内容拷进result
}
```
替换必须用 `strcpy` 把内容搬过去。不能写 `result = temp`——数组名不能赋值，而且那样也只是想让两个指针指到同一块内存，原数组根本没变。

最后看输出格式：
* 在一行中用以下格式输出最小的字符串，也就是 `Min is: ` 加结果。

```c
printf("Min is: %s", result);
```
`Min is: ` 里的空格和冒号都要和题目一致，少一个空格就是格式错误。

样例验证：`Li`、`Wang`、`Zha`、`Jin`、`Xian` 按首字母比，`J` < `L` < `W` < `X` < `Z`，最小的是 `Jin` ✓

**完整代码**：
```c
#include <stdio.h>
int main(){
    int n;
    scanf("%d", &n);
    char result[80] = {};
    scanf("%s", result);
    for(int i = 1;i < n;i++){
        char temp[80];
        scanf("%s", temp);
        if(strcmp(temp, result) < 0){
            strcpy(result, temp);
        }
    }
    printf("Min is: %s", result);
}
```

## 7-2 字符串排序

本题要求编写程序，读入5个字符串，按由小到大的顺序输出。

**输入格式**：  
输入为由空格分隔的5个非空字符串，每个字符串不包括空格、制表符、换行符等空白字符，长度小于80。

**输出格式**：  
按照以下格式输出排序后的结果：
```c
After sorted:
每行一个字符串
```
**输入样例**：
```c
red yellow blue black white
```
**输出样例**：
```c
After sorted:
black
blue
red
white
yellow
```
**解析**：  
先看输入格式：
* 输入为由空格分隔的5个非空字符串，每个字符串不包括空格、制表符、换行符等空白字符，长度小于80。

5 个字符串、每个最长 79 个字符，正好可以一个占一行地放进二维数组：`char p[5][80];`，`p[i]` 就是第 i 个字符串（它本身是一个长度为 80 的字符数组）。又因为单词之间用空格分隔、单词内部没有空白字符，所以 `scanf("%s", p[i])` 正好一次读一个：
```c
char p[5][80];
for(int i = 0;i < 5;i++){
    scanf("%s", p[i]);
}
```
注意 `p[i]` 本身就是地址（第 i 行的首地址），不需要再加 `&`。

再看题目要求，来确定我们需要如何处理：
* 读入5个字符串，按由小到大的顺序输出。

排序要解决两件事：比较和交换。比较用 `strcmp`；交换不能直接写 `p[j] = p[j+1]`（数组不能赋值），要借一个临时数组、用 `strcpy` 把内容腾挪过去：
```c
char temp[80];
strcpy(temp, p[j]);      #先把p[j]存起来
strcpy(p[j], p[j + 1]);  #p[j+1]盖到p[j]上
strcpy(p[j + 1], temp);  #再把存起来的内容放回p[j+1]
```
排序算法用最基础的冒泡：外层走 4 趟（5 个元素排好只需要 4 趟），内层相邻两个比较，前面的比后面大就交换，一趟下来最大的会被推到末尾：
```c
for(int i = 1;i < 5;i++){
    for(int j = 0;j < 5;j++){
        if(strcmp(p[j], p[j + 1]) > 0){
            ... 三个strcpy交换 ...
        }
    }
}
```
`strcmp(...) > 0` 就表示 `p[j]` 比 `p[j+1]` 大，这两个位置该换过来。

最后看输出格式：
* 按照以下格式输出排序后的结果：先一行 `After sorted:`，然后每行一个字符串。

所以先打印标题（不带换行），再循环打印每个字符串，每个前面补一个 `\n`：
```c
printf("After sorted:");
for(int i = 0;i < 5;i++){
    printf("\n%s", p[i]);
}
```
把换行放在 `%s` 前面，正好做到“标题单独一行、每个字符串各占一行”，末尾不会多出一个空行。

样例验证：`red yellow blue black white` 排完是 `black blue red white yellow`——`black` 和 `blue` 前两位都是 `bl`，第三位 `a` < `u`，所以 `black` 在前；其余按首字母 `r` < `w` < `y` 依次排好 ✓

**完整代码**：
```c
#include <stdio.h>
int main(){
    char p[5][80];
    for(int i = 0;i < 5;i++){
        scanf("%s", p[i]);
    }
    for(int i = 1;i < 5;i++){
        for(int j = 0;j < 5;j++){
            if(strcmp(p[j], p[j + 1]) > 0){
                char temp[80];
                strcpy(temp, p[j]);
                strcpy(p[j], p[j + 1]);
                strcpy(p[j + 1], temp);
            }
        }
    }
    printf("After sorted:");
    for(int i = 0;i < 5;i++){
        printf("\n%s", p[i]);
    }
}
```
