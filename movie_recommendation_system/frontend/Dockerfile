# 基于Node.js 18的官方镜像
FROM node:18-alpine

# 设置工作目录
WORKDIR /app

# 复制package.json和package-lock.json文件
COPY package*.json ./

# 安装npm依赖
RUN npm install

# 复制项目文件
COPY . .

# 暴露端口
EXPOSE 5173

# 运行开发服务器
CMD ["npm", "run", "dev"]