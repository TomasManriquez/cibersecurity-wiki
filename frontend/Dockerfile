FROM node:18-alpine

WORKDIR /app

# Copiar archivos de dependencias
COPY package*.json ./

# Instalar dependencias con legacy-peer-deps
RUN npm install --legacy-peer-deps

# Copiar código fuente
COPY . .

# Crear usuario no-root
RUN addgroup -g 1001 -S nodejs && \
    adduser -S viteuser -u 1001 -G nodejs

# Cambiar permisos
RUN chown -R viteuser:nodejs /app

# Cambiar a usuario no-root
USER viteuser

# Exponer puerto
EXPOSE 3000

# Comando de inicio (desarrollo)
CMD ["npm", "run", "dev"]
