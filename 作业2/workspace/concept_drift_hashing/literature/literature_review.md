# 文献调研记录

检索日期：2026-06-19

## 核心文献

1. Lu et al., *Learning under Concept Drift: A Review*. 该综述将概念漂移研究整理为检测、理解和适应三个组成部分，并指出不处理漂移会降低流式学习效果。  
   https://arxiv.org/abs/2004.05785

2. Huang, Yang, and Zheng, *Online Hashing*. 该工作指出多数哈希模型是离线方法，并提出使用被动-激进更新处理顺序到达的数据，说明在线更新哈希函数具有理论和实践依据。  
   https://arxiv.org/abs/1704.01897

3. Gong et al., *Iterative Quantization: A Procrustean Approach to Learning Binary Codes for Large-scale Image Retrieval*. ITQ 通过正交旋转降低二值量化误差，是静态数据依赖哈希的重要基线。  
   IEEE TPAMI 35(12), 2013. DOI: 10.1109/TPAMI.2012.193

4. Gionis, Indyk, and Motwani, *Similarity Search in High Dimensions via Hashing*. 该工作奠定了通过局部敏感哈希进行高维近似相似性搜索的经典基线。  
   VLDB 1999.

## 研究缺口与本实验定位

已有工作表明流式数据需要适应机制，且在线哈希可通过更新模型处理顺序数据。本作业不复现复杂的监督在线哈希，而是研究一个更轻量、透明的问题：当判别子空间旋转时，基于近期窗口重估无监督 PCA-ITQ 是否足以减缓静态哈希性能衰减。

## 文献使用声明

文献用于提出问题、定义基线和解释结果。实验数据与数值均由本地脚本实际生成，不从文献中复制或虚构。

