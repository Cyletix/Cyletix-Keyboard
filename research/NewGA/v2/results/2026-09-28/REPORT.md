# NewGA-2 桌面布局搜索

状态：验证集选型，测试集仅报告；完成任务 93106；搜索小时 8.031

汉明预算统计全部30物理位置；分号挪到P本身也计改动。不是每个预算均独立全局最优。

| 分号位置 | 预算 | 实改 | 训练综合分↓ | 测试原始移动下降 | 保留前沿候选 |
|---|---:|---:|---:|---:|---:|
| semicolon_home | 2 | 2 | 0.81906 | 18.82% | 12 |
| semicolon_home | 3 | 3 | 0.78161 | 15.12% | 12 |
| semicolon_home | 4 | 4 | 0.72106 | 21.76% | 12 |
| semicolon_home | 5 | 5 | 0.70999 | 22.42% | 12 |
| semicolon_home | 6 | 6 | 0.68984 | 23.00% | 12 |
| semicolon_home | 7 | 7 | 0.68022 | 23.71% | 12 |
| semicolon_home | 8 | 8 | 0.67201 | 24.53% | 12 |
| semicolon_home | 9 | 9 | 0.66439 | 25.77% | 12 |
| semicolon_home | 10 | 10 | 0.65352 | 25.91% | 12 |
| semicolon_home | 11 | 11 | 0.64602 | 27.56% | 12 |
| semicolon_home | 12 | 12 | 0.63921 | 27.55% | 12 |
| semicolon_home | 14 | 14 | 0.62444 | 28.73% | 12 |
| semicolon_home | 16 | 16 | 0.61412 | 29.17% | 12 |
| semicolon_home | 20 | 20 | 0.58173 | 31.20% | 12 |
| semicolon_home | 26 | 25 | 0.57705 | 32.13% | 12 |
| semicolon_home | 27 | 25 | 0.57705 | 32.13% | 12 |
| semicolon_p | 2 | 2 | 0.92302 | 0.48% | 1 |
| semicolon_p | 3 | 3 | 0.80447 | 19.19% | 9 |
| semicolon_p | 4 | 4 | 0.76771 | 15.67% | 12 |
| semicolon_p | 5 | 5 | 0.70648 | 22.12% | 12 |
| semicolon_p | 6 | 6 | 0.69541 | 22.79% | 12 |
| semicolon_p | 7 | 7 | 0.67526 | 23.37% | 12 |
| semicolon_p | 8 | 8 | 0.66563 | 24.50% | 12 |
| semicolon_p | 9 | 9 | 0.65742 | 24.90% | 12 |
| semicolon_p | 10 | 10 | 0.64974 | 26.65% | 12 |
| semicolon_p | 11 | 11 | 0.63894 | 26.28% | 12 |
| semicolon_p | 12 | 12 | 0.63434 | 26.84% | 12 |
| semicolon_p | 14 | 14 | 0.62087 | 27.71% | 12 |
| semicolon_p | 16 | 16 | 0.59972 | 29.19% | 12 |
| semicolon_p | 20 | 20 | 0.57254 | 31.59% | 12 |
| semicolon_p | 26 | 25 | 0.55934 | 31.99% | 12 |
| semicolon_p | 27 | 25 | 0.55934 | 31.99% | 12 |

## semicolon_home / H≤2

```text
q w e r t | y u i o n
a s d f g | h j k l ;
z x c v b | p m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.601718
- ergo_move: 1.641208
- posture: 3.788127
- same_finger_different_key: 0.078569
- same_hand: 0.433320
- hand_imbalance: 0.044034
- 八指负荷：12.5%, 6.8%, 12.8%, 15.7%, 20.1%, 13.7%, 7.9%, 10.5%

## semicolon_home / H≤3

```text
q w u r t | y p i o e
a s d f g | h j k l ;
z x c v b | n m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.629169
- ergo_move: 1.762022
- posture: 3.470892
- same_finger_different_key: 0.046451
- same_hand: 0.427725
- hand_imbalance: 0.100133
- 八指负荷：12.5%, 6.8%, 10.0%, 15.7%, 24.0%, 13.7%, 7.9%, 9.4%

## semicolon_home / H≤4

```text
q w e r t | y d i o n
a s u f g | h j k l ;
z x c v b | p m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.579966
- ergo_move: 1.643028
- posture: 3.712343
- same_finger_different_key: 0.032694
- same_hand: 0.417370
- hand_imbalance: 0.017839
- 八指负荷：12.5%, 6.8%, 15.9%, 15.7%, 17.0%, 13.7%, 7.9%, 10.5%

## semicolon_home / H≤5

```text
q w e p t | y d i o n
a s u f g | h j k l ;
z x c v b | r m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.575029
- ergo_move: 1.656712
- posture: 3.676352
- same_finger_different_key: 0.028487
- same_hand: 0.403790
- hand_imbalance: 0.008170
- 八指负荷：12.5%, 6.8%, 15.9%, 14.4%, 18.3%, 13.7%, 7.9%, 10.5%

## semicolon_home / H≤6

```text
q w e r t | y d i o n
a s u z g | h j k l ;
p x c v b | f m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.570714
- ergo_move: 1.528738
- posture: 3.592319
- same_finger_different_key: 0.029229
- same_hand: 0.414206
- hand_imbalance: 0.009170
- 八指负荷：10.4%, 6.8%, 15.9%, 17.4%, 17.4%, 13.7%, 7.9%, 10.5%

## semicolon_home / H≤7

```text
q w e r t | y d i u n
a s o z g | h j k l ;
p x c v b | f m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.565479
- ergo_move: 1.511403
- posture: 3.603331
- same_finger_different_key: 0.028591
- same_hand: 0.406662
- hand_imbalance: 0.006061
- 八指负荷：10.4%, 6.8%, 15.2%, 17.4%, 17.4%, 13.7%, 8.7%, 10.5%

## semicolon_home / H≤8

```text
q w e c t | y d i o n
a s u f g | h j k l ;
v x p z b | r m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.559408
- ergo_move: 1.460635
- posture: 3.520188
- same_finger_different_key: 0.027364
- same_hand: 0.403790
- hand_imbalance: 0.008170
- 八指负荷：9.9%, 6.8%, 15.9%, 17.0%, 18.3%, 13.7%, 7.9%, 10.5%

## semicolon_home / H≤9

```text
q w e c t | y j i o n
a s u f g | h d k l ;
v x p z b | r m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.550237
- ergo_move: 1.452050
- posture: 3.476173
- same_finger_different_key: 0.027364
- same_hand: 0.403790
- hand_imbalance: 0.008170
- 八指负荷：9.9%, 6.8%, 15.9%, 17.0%, 18.3%, 13.7%, 7.9%, 10.5%

## semicolon_home / H≤10

```text
q w e c t | y d i r n
a s o f g | h j k u ;
v x p z b | l m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.549172
- ergo_move: 1.418886
- posture: 3.490141
- same_finger_different_key: 0.025522
- same_hand: 0.397099
- hand_imbalance: 0.023401
- 八指负荷：9.9%, 6.8%, 15.2%, 17.0%, 18.4%, 13.7%, 8.6%, 10.5%

## semicolon_home / H≤11

```text
q w e r t | y d i c n
a s o z g | h l k u ;
p x v j b | f m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.536962
- ergo_move: 1.399007
- posture: 3.519046
- same_finger_different_key: 0.026774
- same_hand: 0.387528
- hand_imbalance: 0.005474
- 八指负荷：10.4%, 6.8%, 15.2%, 17.4%, 17.6%, 13.7%, 8.5%, 10.5%

## semicolon_home / H≤12

```text
q w e j z | y d i t n
a s o f g | h l k u ;
v x p c b | r m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.537001
- ergo_move: 1.365788
- posture: 3.509921
- same_finger_different_key: 0.024988
- same_hand: 0.374672
- hand_imbalance: 0.044738
- 八指负荷：9.9%, 6.8%, 15.2%, 15.9%, 18.5%, 13.7%, 9.5%, 10.5%

## semicolon_home / H≤14

```text
q w e c t | k y i r n
a s o z g | h d f u ;
p x v j b | l m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.528291
- ergo_move: 1.360815
- posture: 3.397260
- same_finger_different_key: 0.027716
- same_hand: 0.367743
- hand_imbalance: 0.008197
- 八指负荷：10.4%, 6.8%, 15.2%, 17.3%, 17.2%, 14.1%, 8.6%, 10.5%

## semicolon_home / H≤16

```text
q w e j z | k y f r i
a s o t g | h d n u ;
v x p c b | l m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.525020
- ergo_move: 1.320734
- posture: 3.284815
- same_finger_different_key: 0.025576
- same_hand: 0.367743
- hand_imbalance: 0.008197
- 八指负荷：9.9%, 6.8%, 15.2%, 17.7%, 17.2%, 11.6%, 8.6%, 13.0%

## semicolon_home / H≤20

```text
q t e j x | f w p r i
a g o y z | l h n u ;
v k c s b | d m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.510004
- ergo_move: 1.325161
- posture: 3.059383
- same_finger_different_key: 0.015751
- same_hand: 0.353407
- hand_imbalance: 0.022538
- 八指负荷：9.9%, 9.6%, 15.2%, 16.5%, 16.1%, 11.2%, 8.6%, 13.0%

## semicolon_home / H≤26

```text
p t o b c | m l f r n
a g e y s | d h i u ;
v k q z j | x w , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.503058
- ergo_move: 1.310469
- posture: 3.027942
- same_finger_different_key: 0.018558
- same_hand: 0.371771
- hand_imbalance: 0.003546
- 八指负荷：9.9%, 9.6%, 15.2%, 15.6%, 16.6%, 14.1%, 8.6%, 10.5%

## semicolon_home / H≤27

```text
p t o b c | m l f r n
a g e y s | d h i u ;
v k q z j | x w , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.503058
- ergo_move: 1.310469
- posture: 3.027942
- same_finger_different_key: 0.018558
- same_hand: 0.371771
- hand_imbalance: 0.003546
- 八指负荷：9.9%, 9.6%, 15.2%, 15.6%, 16.6%, 14.1%, 8.6%, 10.5%

## semicolon_p / H≤2

```text
q w e r t | y u i o ;
a s d f g | h j k l p
z x c v b | n m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.737651
- ergo_move: 1.932535
- posture: 3.312135
- same_finger_different_key: 0.091375
- same_hand: 0.433320
- hand_imbalance: 0.044034
- 八指负荷：12.5%, 6.8%, 12.8%, 15.7%, 29.8%, 13.7%, 7.9%, 0.7%

## semicolon_p / H≤3

```text
q w e r t | y u i o ;
a s d f g | h j k l n
z x c v b | p m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.599009
- ergo_move: 1.630475
- posture: 3.376959
- same_finger_different_key: 0.078569
- same_hand: 0.433320
- hand_imbalance: 0.044034
- 八指负荷：12.5%, 6.8%, 12.8%, 15.7%, 20.1%, 13.7%, 7.9%, 10.5%

## semicolon_p / H≤4

```text
q w u r t | y p i o ;
a s d f g | h j k l e
z x c v b | n m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.625083
- ergo_move: 1.745831
- posture: 3.102966
- same_finger_different_key: 0.046451
- same_hand: 0.427725
- hand_imbalance: 0.100133
- 八指负荷：12.5%, 6.8%, 10.0%, 15.7%, 24.0%, 13.7%, 7.9%, 9.4%

## semicolon_p / H≤5

```text
q w e r t | y d i o ;
a s u f g | h j k l n
z x c v b | p m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.577258
- ergo_move: 1.632295
- posture: 3.301175
- same_finger_different_key: 0.032694
- same_hand: 0.417370
- hand_imbalance: 0.017839
- 八指负荷：12.5%, 6.8%, 15.9%, 15.7%, 17.0%, 13.7%, 7.9%, 10.5%

## semicolon_p / H≤6

```text
q w e p t | y d i o ;
a s u f g | h j k l n
z x c v b | r m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.572321
- ergo_move: 1.645979
- posture: 3.265183
- same_finger_different_key: 0.028487
- same_hand: 0.403790
- hand_imbalance: 0.008170
- 八指负荷：12.5%, 6.8%, 15.9%, 14.4%, 18.3%, 13.7%, 7.9%, 10.5%

## semicolon_p / H≤7

```text
q w e r t | y d i o ;
a s u z g | h j k l n
p x c v b | f m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.568006
- ergo_move: 1.518005
- posture: 3.181151
- same_finger_different_key: 0.029229
- same_hand: 0.414206
- hand_imbalance: 0.009170
- 八指负荷：10.4%, 6.8%, 15.9%, 17.4%, 17.4%, 13.7%, 7.9%, 10.5%

## semicolon_p / H≤8

```text
q w e p t | y d i o ;
a s u f g | h j k l n
v x c z b | r m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.559620
- ergo_move: 1.514592
- posture: 3.106554
- same_finger_different_key: 0.027364
- same_hand: 0.403790
- hand_imbalance: 0.008170
- 八指负荷：9.9%, 6.8%, 15.9%, 17.0%, 18.3%, 13.7%, 7.9%, 10.5%

## semicolon_p / H≤9

```text
q w e c t | y d i o ;
a s u f g | h j k l n
v x p z b | r m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.556700
- ergo_move: 1.449903
- posture: 3.109020
- same_finger_different_key: 0.027364
- same_hand: 0.403790
- hand_imbalance: 0.008170
- 八指负荷：9.9%, 6.8%, 15.9%, 17.0%, 18.3%, 13.7%, 7.9%, 10.5%

## semicolon_p / H≤10

```text
q w e r t | y d i c ;
a s o f g | h j k u n
p x v z b | l m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.543673
- ergo_move: 1.423315
- posture: 3.095702
- same_finger_different_key: 0.025867
- same_hand: 0.417869
- hand_imbalance: 0.020678
- 八指负荷：10.4%, 6.8%, 15.2%, 16.7%, 18.4%, 13.7%, 8.5%, 10.5%

## semicolon_p / H≤11

```text
q w e c t | y d i r ;
a s o f g | h j k u n
v x p z b | l m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.546464
- ergo_move: 1.408154
- posture: 3.078973
- same_finger_different_key: 0.025522
- same_hand: 0.397099
- hand_imbalance: 0.023401
- 八指负荷：9.9%, 6.8%, 15.2%, 17.0%, 18.4%, 13.7%, 8.6%, 10.5%

## semicolon_p / H≤12

```text
q w e r p | f l i t ;
a s o y g | h j k u n
v x c z b | d m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.542320
- ergo_move: 1.433434
- posture: 2.914697
- same_finger_different_key: 0.027121
- same_hand: 0.396621
- hand_imbalance: 0.010165
- 八指负荷：9.9%, 6.8%, 15.2%, 17.6%, 16.8%, 13.7%, 9.5%, 10.5%

## semicolon_p / H≤14

```text
q w e c t | y d p r ;
a s o l g | h j n u i
v x k z b | f m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.535846
- ergo_move: 1.383683
- posture: 2.888381
- same_finger_different_key: 0.026548
- same_hand: 0.394647
- hand_imbalance: 0.003658
- 八指负荷：9.9%, 6.8%, 15.2%, 18.0%, 17.4%, 11.2%, 8.6%, 13.0%

## semicolon_p / H≤16

```text
q w e c t | f l p r ;
a s o z g | h d n u i
v x k j b | y m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.524878
- ergo_move: 1.344066
- posture: 2.769231
- same_finger_different_key: 0.026755
- same_hand: 0.369817
- hand_imbalance: 0.008185
- 八指负荷：9.9%, 6.8%, 15.2%, 17.7%, 17.6%, 11.2%, 8.6%, 13.0%

## semicolon_p / H≤20

```text
q g e x j | k w f r ;
a s o z y | l h n u i
v p c t b | d m , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.507108
- ergo_move: 1.360689
- posture: 2.584192
- same_finger_different_key: 0.016906
- same_hand: 0.351630
- hand_imbalance: 0.022527
- 八指负荷：9.9%, 10.4%, 15.2%, 15.6%, 15.7%, 11.6%, 8.6%, 13.0%

## semicolon_p / H≤26

```text
q t o b c | f m p r ;
a g e y s | l h n u i
v k x z j | d w , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.504124
- ergo_move: 1.298304
- posture: 2.543167
- same_finger_different_key: 0.015751
- same_hand: 0.353407
- hand_imbalance: 0.022538
- 八指负荷：9.9%, 9.6%, 15.2%, 16.5%, 16.1%, 11.2%, 8.6%, 13.0%

## semicolon_p / H≤27

```text
q t o b c | f m p r ;
a g e y s | l h n u i
v k x z j | d w , . /
```

测试原始指标（不是实际毫秒）：
- raw_move: 0.504124
- ergo_move: 1.298304
- posture: 2.543167
- same_finger_different_key: 0.015751
- same_hand: 0.353407
- hand_imbalance: 0.022538
- 八指负荷：9.9%, 9.6%, 15.2%, 16.5%, 16.1%, 11.2%, 8.6%, 13.0%
