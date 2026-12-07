---
title: "高等数学作业 4-3"
description: 
date: 2026-12-08T00:55:46+08:00
slug: math/4-3
categories:
    - math
tags:
# comments: true
# draft: true
math: true
build:
    list: always    # Change to "never" to hide the page from the list
---
>此文章由 GPT-6 生成，可能会出错，请仔细甄别

这节课与之前的求导有很大关系。你之前学过乘积求导、链式法则，现在我们要学习它们的反向应用。

# **第一部分：先理解什么是分部积分法**

## **一、为什么需要分部积分？**

之前我们学过：

\\[ (x^2)'=2x \\]

所以：

\\[ \int 2x\\,dx=x^2+C \\]

这就是求导的反向运算。

但是，如果遇到两个函数相乘，例如：

\\[ \int x\sin x\\,dx \\]

就不能简单地分别积分，然后把结果相乘。

例如：

\\[ \int x\\,dx=\frac{x^2}{2} \\]

\\[ \int\sin x\\,dx=-\cos x \\]

但不能直接认为：

\\[ \int x\sin x\\,dx =-\frac{x^2}{2}\cos x \\]

这是错误的。

原因是：乘积的求导规则不是两个导数直接相乘。

我们之前学过：

\\[ (uv)'=u'v+uv' \\]

分部积分法就是从这个求导法则推导出来的。

## **二、分部积分公式**

先把乘积求导公式两边积分：

\\[ \int(uv)'\\,dx = \int u'v\\,dx+\int uv'\\,dx \\]

因为：

\\[ \int(uv)'\\,dx=uv \\]

所以：

\\[ uv=\int u'v\\,dx+\int uv'\\,dx \\]

移项：

\\[ \boxed{ \int u\\,dv=uv-\int v\\,du } \\]

这就是分部积分公式。

这里有四个符号需要理解：

| 符号       | 含义                 |
| -------- | ------------------ |
| \\(u\\)  | 选择的一个函数            |
| \\(du\\) | 对 \\(u\\) 求微分      |
| \\(dv\\) | 另一个部分              |
| \\(v\\)  | 对 \\(dv\\) 积分得到的函数 |

做题时，我们通常按照下面的步骤：

1. 把被积函数拆成 \\(u\\) 和 \\(dv\\)；
2. 求出 \\(du\\)；
3. 对 \\(dv\\) 积分，得到 \\(v\\)；
4. 代入分部积分公式；
5. 继续计算剩余积分。

**分部积分公式（必须记住）**

\\[ \boxed{\int u\\,dv=uv-\int v\\,du} \\]

注意中间是减号，不是加号。

## **三、如何选择&#x20;**\\(u\\)**&#x20;和&#x20;**\\(dv\\)**？**

这其实是分部积分最重要的技巧。

通常我们希望：

- \\(u\\) 求导以后变得更简单；
- \\(dv\\) 积分以后容易计算。

例如：

\\[ \int x\sin x\\,dx \\]

可以选择：

\\[ u=x,\qquad dv=\sin x\\,dx \\]

因为：

\\[ du=dx \\]

而：

\\[ v=-\cos x \\]

这样代入公式以后，剩下的积分就变成：

\\[ \int\cos x\\,dx \\]

比原来简单得多。

另外，对于下面几类函数，可以优先考虑：

| 函数                                  | 通常的选择           |
| ----------------------------------- | --------------- |
| \\(\ln x\\)                         | 作为 \\(u\\)      |
| \\(\arcsin x\\)                     | 作为 \\(u\\)      |
| 多项式 \\(x^n\\)                       | 经常作为 \\(u\\)    |
| \\(e^x\\)、\\(\sin x\\)、\\(\cos x\\) | 经常放在 \\(dv\\) 中 |

这只是常用经验，并不是绝对规则。

# **第二部分：§4.3 第1题——求下列不定积分**

## **（1）**\\(\displaystyle\int x\sin x\\,dx\\)

这是最基础的分部积分题。

### **第一步：选择&#x20;**\\(u\\)**&#x20;和&#x20;**\\(dv\\)

原式：

\\[ \int x\sin x\\,dx \\]

我们选择：

\\[ u=x \\]

\\[ dv=\sin x\\,dx \\]

为什么这样选择？

因为 \\(x\\) 求导后会变成 1，而 \\(\sin x\\) 很容易积分。

### **第二步：分别计算&#x20;**\\(du\\)**&#x20;和&#x20;**\\(v\\)

对 \\(u=x\\) 求微分：

\\[ du=dx \\]

对 \\(dv=\sin x\\,dx\\) 积分：

\\[ v=\int\sin x\\,dx=-\cos x \\]

这里要记住高中三角函数积分的基础关系：

\\[ (\cos x)'=-\sin x \\]

所以：

\\[ \int\sin x\\,dx=-\cos x+C \\]

### **第三步：代入分部积分公式**

公式：

\\[ \int u\\,dv=uv-\int v\\,du \\]

代入：

\\[ \begin{aligned} \int x\sin x\\,dx &=x(-\cos x)-\int(-\cos x)\\,dx\\\ &=-x\cos x+\int\cos x\\,dx \end{aligned} \\]

### **第四步：计算剩余积分**

因为：

\\[ \int\cos x\\,dx=\sin x \\]

所以：

\\[ \boxed{ \int x\sin x\\,dx=-x\cos x+\sin x+C } \\]

其中 \\(C\\) 是任意常数。

验证一下答案

对结果求导：

\\[ (-x\cos x+\sin x)' \\]

使用乘积求导法则：

\\[ =-\cos x+x\sin x+\cos x \\]

中间两项抵消：

\\[ =x\sin x \\]

与原来的被积函数完全相同，所以答案正确。

## **（2）**\\(\displaystyle\int\ln x\\,dx\\)

这道题有一个特点：只有一个函数，没有明显的两个函数相乘。

但我们可以人为地把它写成：

\\[ \int\ln x\cdot1\\,dx \\]

也就是说：

\\[ u=\ln x \\]

\\[ dv=dx \\]

这种技巧在分部积分中非常常用。

### **第一步：选择&#x20;**\\(u\\)**&#x20;和&#x20;**\\(dv\\)

\\[ u=\ln x \\]

\\[ dv=dx \\]

### **第二步：求&#x20;**\\(du\\)**&#x20;和&#x20;**\\(v\\)

我们之前学过：

\\[ (\ln x)'=\frac1x \\]

因此：

\\[ du=\frac1x\\,dx \\]

对 \\(dv=dx\\) 积分：

\\[ v=x \\]

### **第三步：代入分部积分公式**

\\[ \begin{aligned} \int\ln x\\,dx &=x\ln x-\int x\cdot\frac1x\\,dx\\\ &=x\ln x-\int1\\,dx \end{aligned} \\]

这里：

\\[ x\cdot\frac1x=1 \\]

所以：

\\[ =x\ln x-x+C \\]

最终答案：

\\[ \boxed{ \int\ln x\\,dx=x\ln x-x+C } \\]

注意：原函数 \\(\ln x\\) 的定义域要求 \\(x>0\\)。

### **为什么这道题需要分部积分？**

因为我们并不直接知道 \\(\ln x\\) 的原函数。

但是它的导数很简单：

\\[ (\ln x)'=\frac1x \\]

所以我们把对数放在 \\(u\\) 的位置，通过求导降低计算难度。

## **（3）**\\(\displaystyle\int\arcsin x\\,dx\\)

这道题和上一题非常相似。

虽然只有一个函数，但我们可以写成：

\\[ \int\arcsin x\cdot1\\,dx \\]

然后使用分部积分法。

### **第一步：选择&#x20;**\\(u\\)**&#x20;和&#x20;**\\(dv\\)

\\[ u=\arcsin x \\]

\\[ dv=dx \\]

为什么选择 \\(\arcsin x\\) 作为 \\(u\\)？

因为我们知道它求导的公式：

\\[ (\arcsin x)'=\frac1{\sqrt{1-x^2}} \\]

求导以后可以转换成比较容易处理的根式分式。

### **第二步：求&#x20;**\\(du\\)**&#x20;和&#x20;**\\(v\\)

\\[ du=\frac1{\sqrt{1-x^2}}\\,dx \\]

\\[ v=x \\]

### **第三步：代入分部积分公式**

\\[ \begin{aligned} \int\arcsin x\\,dx &=x\arcsin x -\int\frac{x}{\sqrt{1-x^2}}\\,dx \end{aligned} \\]

现在需要计算剩余积分：

\\[ \int\frac{x}{\sqrt{1-x^2}}\\,dx \\]

### **第四步：计算剩余积分**

这一步需要用到换元积分法。

令：

\\[ t=1-x^2 \\]

两边求微分：

\\[ dt=-2x\\,dx \\]

所以：

\\[ x\\,dx=-\frac12dt \\]

原积分变成：

\\[ \begin{aligned} \int\frac{x}{\sqrt{1-x^2}}\\,dx &=-\frac12\int\frac1{\sqrt t}\\,dt\\\ &=-\frac12\int t^{-\frac12}\\,dt \end{aligned} \\]

使用幂函数积分公式：

\\[ \int t^n\\,dt=\frac{t^{n+1}}{n+1}+C \qquad(n\ne-1) \\]

得到：

\\[ \begin{aligned} &=-\frac12\cdot \frac{t^{\frac12}}{\frac12}\\\ &=-t^{\frac12}\\\ &=-\sqrt t \end{aligned} \\]

把 \\(t=1-x^2\\) 代回来：

\\[ \boxed{ \int\frac{x}{\sqrt{1-x^2}}\\,dx =-\sqrt{1-x^2} } \\]

### **第五步：代回原式**

原式是：

\\[ x\arcsin x -\int\frac{x}{\sqrt{1-x^2}}\\,dx \\]

因此：

\\[ =x\arcsin x-(-\sqrt{1-x^2}) \\]

最终：

\\[ \boxed{ \int\arcsin x\\,dx =x\arcsin x+\sqrt{1-x^2}+C } \\]

注意这里的加号很容易弄错。

因为分部积分公式本身有减号，而后面的积分结果又是负数，所以最终变成加号。

这个原函数的公式在 \\(-1\<x<1\\) 内可以直接求导验证。

## **（4）**\\(\displaystyle\int xe^{-x}\\,dx\\)

这道题的核心是指数函数求导和积分，以及分部积分法。

### **第一步：选择&#x20;**\\(u\\)**&#x20;和&#x20;**\\(dv\\)

\\[ u=x \\]

\\[ dv=e^{-x}\\,dx \\]

为什么这样选？

因为 \\(x\\) 求导以后变成 1，而 \\(e^{-x}\\) 很容易积分。

### **第二步：计算&#x20;**\\(du\\)**&#x20;和&#x20;**\\(v\\)

\\[ du=dx \\]

接下来算：

\\[ v=\int e^{-x}\\,dx \\]

高中指数知识中：

\\[ (e^{-x})'=-e^{-x} \\]

因此：

\\[ v=-e^{-x} \\]

注意，前面必须有负号。

### **第三步：代入分部积分公式**

\\[ \begin{aligned} \int xe^{-x}\\,dx &=x(-e^{-x})-\int(-e^{-x})\\,dx\\\ &=-xe^{-x}+\int e^{-x}\\,dx \end{aligned} \\]

而：

\\[ \int e^{-x}\\,dx=-e^{-x} \\]

所以：

\\[ =-xe^{-x}-e^{-x}+C \\]

提取公因式：

\\[ \boxed{ \int xe^{-x}\\,dx=-(x+1)e^{-x}+C } \\]

# **第三部分：§4.3 第2题——求下列不定积分**

这一题比第一题综合性更强，共有四小题。

第一个题目需要处理对数与多项式的乘积；第二个题目需要连续使用分部积分；第三个题目需要先换元再分部积分；第四个题目需要先换元，将根号指数转换成容易计算的形式。

## **（1）**\\(\displaystyle\int x\ln(x-1)\\,dx\\)

这道题非常值得掌握，因为它同时用到了分部积分、分式运算和多项式除法。

### **第一步：选择&#x20;**\\(u\\)**&#x20;和&#x20;**\\(dv\\)

原式：

\\[ \int x\ln(x-1)\\,dx \\]

我们选择：

\\[ u=\ln(x-1) \\]

\\[ dv=x\\,dx \\]

为什么？

因为对数求导后会变成简单的分式，而 \\(x\\) 很容易积分。

### **第二步：求&#x20;**\\(du\\)**&#x20;和&#x20;**\\(v\\)

对数求导：

\\[ du=\frac1{x-1}\\,dx \\]

多项式积分：

\\[ v=\int x\\,dx=\frac{x^2}{2} \\]

### **第三步：使用分部积分公式**

\\[ \int u\\,dv=uv-\int v\\,du \\]

代入：

\\[ \begin{aligned} I &=\frac{x^2}{2}\ln(x-1) -\frac12\int\frac{x^2}{x-1}\\,dx \end{aligned} \\]

现在问题变成：

\\[ \int\frac{x^2}{x-1}\\,dx \\]

### **第四步：学习多项式除法**

这里涉及一个高中代数知识：多项式除法。

我们需要把：

\\[ \frac{x^2}{x-1} \\]

拆成几个更简单的项。

观察：

\\[ x^2=(x-1)(x+1)+1 \\]

为什么成立？

先展开：

\\[ (x-1)(x+1)=x^2-1 \\]

因此：

\\[ (x-1)(x+1)+1=x^2 \\]

两边除以 \\(x-1\\)：

\\[ \frac{x^2}{x-1} =x+1+\frac1{x-1} \\]

这样就得到了容易积分的形式。

### **第五步：计算剩余积分**

\\[ \begin{aligned} I ={}&\frac{x^2}{2}\ln(x-1)\\\ &-\frac12\int\left(x+1+\frac1{x-1}\right)dx \end{aligned} \\]

分别积分：

\\[ \int x\\,dx=\frac{x^2}{2} \\]

\\[ \int1\\,dx=x \\]

\\[ \int\frac1{x-1}\\,dx=\ln|x-1| \\]

所以：

\\[ \begin{aligned} I ={}&\frac{x^2}{2}\ln(x-1)\\\ &-\frac12\left( \frac{x^2}{2}+x+\ln|x-1| \right)+C \end{aligned} \\]

因为原函数 \\(\ln(x-1)\\) 在实数范围要求 \\(x>1\\)，所以：

\\[ \ln|x-1|=\ln(x-1) \\]

最终答案：

\\[ \boxed{ I=\frac{x^2-1}{2}\ln(x-1) -\frac{x^2}{4}-\frac{x}{2}+C } \\]

**本题重点：** 遇到多项式除以多项式，可以先做多项式除法，尽量把分式化成简单的多项式与基本分式。

## **（2）**\\(\displaystyle\int\frac{\ln^3x}{x^2}\\,dx\\)

这道题是本节较难的一题。

需要连续使用分部积分法，直到剩下的积分变得简单。

先明确：

\\[ \ln^3x=(\ln x)^3 \\]

不是 \\(\ln(x^3)\\)。

### **第一步：把分母改写成负指数**

\\[ \frac1{x^2}=x^{-2} \\]

原式：

\\[ I=\int x^{-2}\ln^3x\\,dx \\]

这样便于选择 \\(dv\\)。

### **第二步：第一次使用分部积分**

选择：

\\[ u=\ln^3x \\]

\\[ dv=x^{-2}\\,dx \\]

求 \\(du\\)：

使用链式法则：

\\[ du=3\ln^2x\cdot\frac1x\\,dx \\]

即：

\\[ du=\frac{3\ln^2x}{x}\\,dx \\]

求 \\(v\\)：

\\[ v=\int x^{-2}\\,dx \\]

根据幂函数积分公式：

\\[ \int x^n\\,dx=\frac{x^{n+1}}{n+1}+C \\]

得到：

\\[ v=-x^{-1}=-\frac1x \\]

代入分部积分公式：

\\[ \begin{aligned} I &=-\frac{\ln^3x}{x} -\int\left(-\frac1x\right) \frac{3\ln^2x}{x}\\,dx\\\ &=-\frac{\ln^3x}{x} +3\int\frac{\ln^2x}{x^2}\\,dx \end{aligned} \\]

为了方便计算，我们令：

\\[ J=\int\frac{\ln^2x}{x^2}\\,dx \\]

因此：

\\[ \boxed{I=-\frac{\ln^3x}{x}+3J} \\]

### **第三步：第二次使用分部积分**

现在计算：

\\[ J=\int x^{-2}\ln^2x\\,dx \\]

选择：

\\[ u=\ln^2x \\]

\\[ dv=x^{-2}\\,dx \\]

分别求出：

\\[ du=\frac{2\ln x}{x}\\,dx \\]

\\[ v=-\frac1x \\]

代入：

\\[ \begin{aligned} J &=-\frac{\ln^2x}{x} -\int\left(-\frac1x\right) \frac{2\ln x}{x}\\,dx\\\ &=-\frac{\ln^2x}{x} +2\int\frac{\ln x}{x^2}\\,dx \end{aligned} \\]

令：

\\[ K=\int\frac{\ln x}{x^2}\\,dx \\]

所以：

\\[ \boxed{J=-\frac{\ln^2x}{x}+2K} \\]

### **第四步：第三次使用分部积分**

现在剩下：

\\[ K=\int x^{-2}\ln x\\,dx \\]

选择：

\\[ u=\ln x \\]

\\[ dv=x^{-2}\\,dx \\]

那么：

\\[ du=\frac1x\\,dx \\]

\\[ v=-\frac1x \\]

代入：

\\[ \begin{aligned} K &=-\frac{\ln x}{x} -\int\left(-\frac1x\right)\frac1x\\,dx\\\ &=-\frac{\ln x}{x} +\int\frac1{x^2}\\,dx \end{aligned} \\]

而：

\\[ \int\frac1{x^2}\\,dx =\int x^{-2}\\,dx=-\frac1x \\]

因此：

\\[ \boxed{K=-\frac{\ln x+1}{x}} \\]

### **第五步：逐步代回**

先代入 \\(K\\)：

\\[ J=-\frac{\ln^2x}{x} -\frac{2(\ln x+1)}x \\]

展开：

\\[ J=-\frac{\ln^2x+2\ln x+2}{x} \\]

再代入原来的 \\(I\\)：

\\[ I=-\frac{\ln^3x}{x}+3J \\]

得到：

\\[ I=-\frac{\ln^3x}{x} -\frac{3\ln^2x+6\ln x+6}{x} \\]

最终：

\\[ \boxed{ I=-\frac{ \ln^3x+3\ln^2x+6\ln x+6 }{x}+C } \\]

### **这道题有什么规律？**

你会发现：

第一次分部积分，\\(\ln^3x\\) 变成 \\(\ln^2x\\)。

第二次分部积分，\\(\ln^2x\\) 变成 \\(\ln x\\)。

第三次分部积分，\\(\ln x\\) 变成常数。

这就是为什么我们选择对数作为 \\(u\\)：每次求导都会降低对数的次数。

## **（3）**\\(\displaystyle\int\cos(\ln x)\\,dx\\)

这道题比较特别：它虽然有分部积分，但直接分部积分并不方便。

我们先使用换元积分法，将对数去掉。

### **第一步：进行换元**

令：

\\[ t=\ln x \\]

因为：

\\[ e^t=x \\]

所以：

\\[ dx=e^t\\,dt \\]

注意，这里为什么可以写成 \\(x=e^t\\)？

因为自然对数和指数函数互为反向运算：

\\[ e^{\ln x}=x \\]

代入原式：

\\[ \begin{aligned} I &=\int\cos(\ln x)\\,dx\\\ &=\int e^t\cos t\\,dt \end{aligned} \\]

现在的问题变成：

\\[ \boxed{I=\int e^t\cos t\\,dt} \\]

### **第二步：第一次使用分部积分**

选择：

\\[ u=\cos t \\]

\\[ dv=e^t\\,dt \\]

得到：

\\[ du=-\sin t\\,dt \\]

\\[ v=e^t \\]

代入分部积分公式：

\\[ \begin{aligned} I &=e^t\cos t-\int e^t(-\sin t)\\,dt\\\ &=e^t\cos t+\int e^t\sin t\\,dt \end{aligned} \\]

为了方便，我们令：

\\[ J=\int e^t\sin t\\,dt \\]

所以：

\\[ I=e^t\cos t+J \\]

### **第三步：第二次使用分部积分**

现在计算：

\\[ J=\int e^t\sin t\\,dt \\]

选择：

\\[ u=\sin t \\]

\\[ dv=e^t\\,dt \\]

得到：

\\[ du=\cos t\\,dt \\]

\\[ v=e^t \\]

代入公式：

\\[ \begin{aligned} J &=e^t\sin t-\int e^t\cos t\\,dt\\\ &=e^t\sin t-I \end{aligned} \\]

### **第四步：将两个式子联立**

刚才得到：

\\[ I=e^t\cos t+J \\]

又：

\\[ J=e^t\sin t-I \\]

将第二个代入第一个：

\\[ I=e^t\cos t+e^t\sin t-I \\]

把右边的 \\(-I\\) 移到左边：

\\[ 2I=e^t\cos t+e^t\sin t \\]

提取公因式：

\\[ 2I=e^t(\sin t+\cos t) \\]

两边除以 2：

\\[ I=\frac12e^t(\sin t+\cos t) \\]

### **第五步：换回&#x20;**\\(x\\)

因为：

\\[ t=\ln x,\qquad e^t=x \\]

所以：

\\[ I=\frac{x}{2} \left(\sin(\ln x)+\cos(\ln x)\right)+C \\]

最终答案：

\\[ \boxed{ \int\cos(\ln x)\\,dx =\frac{x}{2} \left[\sin(\ln x)+\cos(\ln x)\right]+C } \\]

这道题特别值得记住一个技巧：

**当分部积分连续两次后，出现了原来的积分&#x20;**\\(I\\)**，不要慌张，把它当成普通方程的未知数移项即可。**

## **（4）**\\(\displaystyle\int e^{\sqrt{3x+9}}\\,dx\\)

这道题需要特别注意根号：

\\[ e^{\sqrt{3x+9}} \\]

整个 \\(3x+9\\) 都在根号里面。

如果直接使用分部积分，会很麻烦。因此我们先换元，再使用分部积分。

### **第一步：进行换元**

令：

\\[ t=\sqrt{3x+9} \\]

两边平方：

\\[ t^2=3x+9 \\]

移项：

\\[ 3x=t^2-9 \\]

所以：

\\[ x=\frac{t^2-9}{3} \\]

两边对 \\(t\\) 求导：

\\[ \frac{dx}{dt}=\frac{2t}{3} \\]

因此：

\\[ dx=\frac{2t}{3}\\,dt \\]

注意这里的 \\(dx\\) 就是自变量的微分。

### **第二步：代入原积分**

原式：

\\[ I=\int e^{\sqrt{3x+9}}\\,dx \\]

因为：

\\[ t=\sqrt{3x+9} \\]

所以：

\\[ e^{\sqrt{3x+9}}=e^t \\]

又：

\\[ dx=\frac{2t}{3}\\,dt \\]

代入：

\\[ I=\int e^t\frac{2t}{3}\\,dt \\]

把常数提出来：

\\[ \boxed{I=\frac23\int te^t\\,dt} \\]

现在你会发现，换元之后变成了我们熟悉的两个函数相乘。

### **第三步：使用分部积分**

选择：

\\[ u=t \\]

\\[ dv=e^t\\,dt \\]

得到：

\\[ du=dt \\]

\\[ v=e^t \\]

代入公式：

\\[ \begin{aligned} I &=\frac23\left(te^t-\int e^t\\,dt\right)\\\ &=\frac23(te^t-e^t)+C \end{aligned} \\]

提取公因式：

\\[ I=\frac23e^t(t-1)+C \\]

### **第四步：换回&#x20;**\\(x\\)

因为：

\\[ t=\sqrt{3x+9} \\]

所以：

\\[ \boxed{ \int e^{\sqrt{3x+9}}\\,dx = \frac23e^{\sqrt{3x+9}} \left(\sqrt{3x+9}-1\right)+C } \\]

这道题的核心是：

先换元，把根号指数化成 \\(e^t\\)，然后再进行分部积分。

# **第四部分：符合高等数学要求的完整答题过程**

下面将 8 道题整理成可以直接写进作业本的规范形式。

## **§4.3 分部积分法**

### **第1题：求下列不定积分**

**（1）**

\\[ \begin{aligned} I&=\int x\sin x\\,dx\\\ &=-x\cos x+\int\cos x\\,dx\\\ &=-x\cos x+\sin x+C \end{aligned} \\]

\\[ \boxed{I=-x\cos x+\sin x+C} \\]

**（2）**

\\[ \begin{aligned} I&=\int\ln x\\,dx\\\ &=x\ln x-\int x\cdot\frac1x\\,dx\\\ &=x\ln x-\int1\\,dx \end{aligned} \\]

\\[ \boxed{I=x\ln x-x+C} \\]

**（3）**

\\[ \begin{aligned} I&=\int\arcsin x\\,dx\\\ &=x\arcsin x-\int\frac{x}{\sqrt{1-x^2}}\\,dx\\\ &=x\arcsin x+\sqrt{1-x^2}+C \end{aligned} \\]

\\[ \boxed{ I=x\arcsin x+\sqrt{1-x^2}+C } \\]

**（4）**

\\[ \begin{aligned} I&=\int xe^{-x}\\,dx\\\ &=-xe^{-x}+\int e^{-x}\\,dx\\\ &=-xe^{-x}-e^{-x}+C \end{aligned} \\]

\\[ \boxed{I=-(x+1)e^{-x}+C} \\]

### **第2题：求下列不定积分**

**（1）**

\\[ \begin{aligned} I&=\int x\ln(x-1)\\,dx\\\ &=\frac{x^2}{2}\ln(x-1) -\frac12\int\frac{x^2}{x-1}\\,dx\\\ &=\frac{x^2}{2}\ln(x-1) -\frac12\int\left(x+1+\frac1{x-1}\right)dx\\\ &=\frac{x^2}{2}\ln(x-1) -\frac{x^2}{4}-\frac{x}{2}\\\ &\quad-\frac12\ln(x-1)+C \end{aligned} \\]

\\[ \boxed{ I=\frac{x^2-1}{2}\ln(x-1) -\frac{x^2}{4}-\frac{x}{2}+C } \\]

**（2）**

\\[ \begin{aligned} I&=\int\frac{\ln^3x}{x^2}\\,dx\\\ &=-\frac{\ln^3x}{x} +3\int\frac{\ln^2x}{x^2}\\,dx\\\ &=-\frac{\ln^3x}{x} -\frac{3\ln^2x}{x} +6\int\frac{\ln x}{x^2}\\,dx\\\ &=-\frac{\ln^3x}{x} -\frac{3\ln^2x}{x} -\frac{6\ln x}{x}\\\ &\quad-\frac6x+C \end{aligned} \\]

因此：

\\[ \boxed{ I=-\frac{\ln^3x+3\ln^2x+6\ln x+6}{x}+C } \\]

**（3）**

令：

\\[ t=\ln x,\qquad x=e^t,\qquad dx=e^t\\,dt \\]

则：

\\[ I=\int e^t\cos t\\,dt \\]

连续使用两次分部积分，得：

\\[ \begin{aligned} I&=e^t\cos t+\int e^t\sin t\\,dt\\\ &=e^t\cos t+e^t\sin t-I \end{aligned} \\]

所以：

\\[ 2I=e^t(\sin t+\cos t) \\]

换回 \\(x\\)，得：

\\[ \boxed{ I=\frac{x}{2} [\sin(\ln x)+\cos(\ln x)]+C } \\]

**（4）**

令：

\\[ t=\sqrt{3x+9} \\]

则：

\\[ t^2=3x+9 \\]

\\[ dx=\frac{2t}{3}\\,dt \\]

所以：

\\[ \begin{aligned} I&=\int e^{\sqrt{3x+9}}\\,dx\\\ &=\frac23\int te^t\\,dt\\\ &=\frac23(te^t-\int e^t\\,dt)\\\ &=\frac23e^t(t-1)+C \end{aligned} \\]

换回 \\(x\\)，得：

\\[ \boxed{ I=\frac23e^{\sqrt{3x+9}} (\sqrt{3x+9}-1)+C } \\]

# **第五部分：本节全部答案汇总**

## **§4.3 答案速查**

**第1题**

| 题号  | 答案                              |
| --- | ------------------------------- |
| （1） | \\(-x\cos x+\sin x+C\\)         |
| （2） | \\(x\ln x-x+C\\)                |
| （3） | \\(x\arcsin x+\sqrt{1-x^2}+C\\) |
| （4） | \\(-(x+1)e^{-x}+C\\)            |

**第2题**

| 题号  | 答案                                                        |
| --- | --------------------------------------------------------- |
| （1） | \\(\frac{x^2-1}{2}\ln(x-1)-\frac{x^2}{4}-\frac{x}{2}+C\\) |
| （2） | \\(-\frac{\ln^3x+3\ln^2x+6\ln x+6}{x}+C\\)                |
| （3） | \\(\frac{x}{2}[\sin(\ln x)+\cos(\ln x)]+C\\)              |
| （4） | \\(\frac23e^{\sqrt{3x+9}}(\sqrt{3x+9}-1)+C\\)             |

# **第六部分：这节课最需要掌握的知识**

这 8 道题虽然形式不同，但基本上都围绕两种方法。

**第一种：直接分部积分。**

\\[ \boxed{\int u\\,dv=uv-\int v\\,du} \\]

适合：

- 多项式乘三角函数；
- 多项式乘指数函数；
- 对数函数；
- 反三角函数；
- 多项式与对数函数相乘。

**第二种：先换元，再分部积分。**

例如：

\\[ \int\cos(\ln x)\\,dx \\]

先令 \\(t=\ln x\\)。

又如：

\\[ \int e^{\sqrt{3x+9}}\\,dx \\]

先令 \\(t=\sqrt{3x+9}\\)。

这样可以先将复杂的内部表达式简化，再使用分部积分。

## **最后做三道基础自测**

分部积分基础检查

**1. 分部积分公式是哪一个？**

A. ∫u dv=uv−∫v du

B. ∫u dv=uv+∫v du

C. ∫u dv=u′v′

**2. 计算 ∫x eˣ dx，分部积分时通常选择什么？**

A. u=eˣ，dv=x dx

B. u=x，dv=eˣ dx

C. u=x，dv=dx

**3. 求 ∫ln x dx，通常把 ln x 作为哪个部分？**

A. u

B. dv

C. v

检查答案

另外，记住一个很重要的检查习惯：**不定积分算完后，对结果求一次导数，看看能不能还原原来的被积函数。** 这是检查积分答案是否正确最直接的方法。