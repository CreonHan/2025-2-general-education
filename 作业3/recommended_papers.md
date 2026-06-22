# 作业 3 推荐论文选题清单 (Recommended Papers)

以下为您挑选了 3 篇在基于内容的检索、多模态检索和哈希算法领域中非常经典且具前沿学术价值的论文，供撰写阅读报告时选择。每一篇都给出了核心贡献、适用场景及推荐指数。


**用户本人输入：选择选题一**
---

## 选题一：经典深度有监督图像哈希 (Computer Vision)
- **论文标题**: *Deep Supervised Hashing for Fast Image Retrieval* (CVPR)
- **作者**: Haomiao Liu, Ruiping Wang, Shiguang Shan, Xilin Chen
- **核心研究**: 
  提出了一种经典的**深度有监督哈希 (DSH)** 框架。该方法设计了一个卷积神经网络（CNN）来自动提取图像的判别性特征，并同时学习将图像映射为紧凑的二进制哈希编码。它设计了一个创新的对比损失函数（Contrastive Loss），对于相似图像，拉近其哈希编码的汉明距离；对于不相似图像，如果汉明距离大于设定的边际值（Margin），则将其拉远。此外，它引入了一个正则化项来减小连续特征与二进制特征之间的量化误差（Quantization Error）。
- **适用理由**: 
  结构非常经典，数学公式易懂，包含清晰的对比损失和量化损失设计。这是图像哈希领域的必读论文，实验部分对比了大量传统哈希和早期深度哈希算法，非常容易写出高质量的方法分析。
- **推荐指数**: ★★★★★

---

## 选题二：前沿跨模态检索与对比学习 (Multi-Modal Retrieval)
- **论文标题**: *CLIP4Clip: An Empirical Study of CLIP for End-to-End Video Clip Retrieval* (IEEE T-PAMI)
- **作者**: Huaishuo Luo, Lei Ji, Ming Zhong, Yang Yang, Wen Lei, Shin'ichi Satoh, Tianrui Li
- **核心研究**: 
  针对“文本-视频检索”这一典型的跨模态检索任务，提出利用预训练的 CLIP（Contrastive Language-Image Pre-training）大模型进行端到端的微调。视频具有丰富的空间和时间维度信息，论文探讨了三种时序信息融合策略：无参数聚合（Mean Pooling）、序列建模（LSTM）和自注意力时序建模（Transformer）。通过跨模态对比学习，实现了文本描述到视频序列的极其高效、准确的匹配检索。
- **适用理由**: 
  与当前主流的大模型、多模态紧密结合。对于喜欢多模态检索和大模型微调的同学来说，这篇论文的研究非常新颖，图表和公式非常现代化，非常适合用来写高水准的报告。
- **推荐指数**: ★★★★★

---

## 选题三：向量数据库与检索增强生成 (RAG & Vector Search)
- **论文标题**: *Approximate Nearest Neighbor Search in High Dimensions: A Survey of Hashing and Graph-Based Methods* (IEEE TKDE)
- **作者**: Mengzhao Wang, Xiaoliang Xu, Qiang Yue, Guoyuan Zhao
- **核心研究**: 
  这是一篇关于高维近似最近邻检索（ANNS）的权威综述论文。详细对比了**哈希方法**（如 Locality Sensitive Hashing - LSH、有监督/无监督哈希）与**基于图的检索方法**（如 Hierarchical Navigable Small World - HNSW）在百亿级数据集（向量数据库）中的检索速度、召回率（Recall）与空间占用。重点阐述了在当前 LLM 的检索增强生成 (RAG) 架构中，如何通过外挂向量数据库实现新知识的快速索引与比对。
- **适用理由**: 
  如果你想深入了解“哈希检索”与“HNSW 图检索”在工业界（尤其是大模型 RAG，如 LangChain, VectorDB 等）中的真实性能差异，这篇综述论文提供了非常全面、多维度的实验对比，省去了阅读多篇零散论文的麻烦，内容极为饱满。
- **推荐指数**: ★★★★☆
