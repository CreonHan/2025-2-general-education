clear all
clc

%% 设置图像文件夹路径
imageFolder = 'database'; % 替换为您的文件夹路径
query_path = "query/0220_364899463.jpg"; % 你的图片路径

imageFiles = dir(fullfile(imageFolder, '*.jpg')); % 获取所有 JPG 图像文件

%% 初始化特征和图像名称的存储
gistFeatures = [];
imageNames = {};
% Parameters:
param.imageSize = [256 256]; % it works also with non-square images
param.orientationsPerScale = [8 8 8 8];
param.numberBlocks = 4;
param.fc_prefilt = 4;

%% 遍历文件夹中的每一张图像，提取图像的GIST特征
for i = 1:length(imageFiles)
    % 获取图像文件名
    imageName = imageFiles(i).name;
    imagePath = fullfile(imageFolder, imageName);
    
    % 读取图像
    img = imread(imagePath);
    
    % 提取 GIST 特征
    [features, ~] = LMgist(img, '',param); % 使用 LMgist 函数提取特征
    
    % 存储特征和图像名称
    gistFeatures = [gistFeatures; features]; % 将特征行向量化并追加
    imageNames{end+1} = imageName; % 添加图像名称
end

%% 显示特征提取结果
disp('提取的 GIST 特征与图像对应:');
for i = 1:length(imageNames)
    fprintf('图像: %s, 特征长度: %d\n', imageNames{i}, length(gistFeatures(i, :)));
end

%% %%%%%%%%  LSH  %%%%%%%%%%
train_fea = gistFeatures;
rng(42); % 设置随机种子
bit = 256; % 哈希码长度
W = randn(size(train_fea,2),bit); % 生成哈希函数
top_k = 10;

XX = train_fea * W;
Y = zeros(size(XX));
Y(XX >= 0)=1;

%% %%%%%%%%  query检索  %%%%%%%%%%
query = imread(query_path);
[query_feature, ~] = LMgist(query, '',param);
query_code = query_feature * W;
q = zeros(size(query_code));
q(query_code >= 0) = 1;

Dhamm = hammingDistanceMatrix(q, Y);
[sortedDhamm, sortedIndices] = sort(Dhamm);

top_k_imgs = sortedIndices(1:top_k);
images = cell(length(top_k_imgs), 1);

%% 读取对应的图像
for i = 1:length(top_k_imgs)
    % 获取当前索引
    idx = top_k_imgs(i);
    
    % 读取图像
    img_path = fullfile(imageFolder,imageNames{idx});
    images{i} = imread(img_path); % 将图像存储在 cell 数组中
end

figure;
imshow(query);
title(['Image ', num2str('query image')]);

figure;

%% 显示读取的图像（可选）
for i = 1:length(images)
    subplot(2, 5, i); % 1 行 N 列的子图
    
    imshow(images{i});
    title(['Image ', num2str(imageNames{top_k_imgs(i)})]);
end


%% 计算汉明距离
function distance = hammingDistanceMatrix(A, B)
    %%% A：查询哈希码
    %%% B: database哈希码

    % 检查输入矩阵的大小是否匹配
    if size(A, 2) ~= size(B, 2)
        error('两个矩阵的列数必须相等。');
    end
    
    % 获取矩阵的行数
    numRowsA = size(A, 1);
    numRowsB = size(B, 1);
    
    % 初始化距离矩阵
    distance = zeros(numRowsA, numRowsB);
    
    % 计算汉明距离
    for i = 1:numRowsA
        for j = 1:numRowsB
            % 计算第 i 行与第 j 行之间的汉明距离
            distance(i, j) = sum(A(i, :) ~= B(j, :));
        end
    end
end


