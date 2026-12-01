# Regra: Contratos Cross-Project

Ao implementar funcionalidades que atravessam mais de um projeto no workspace:

1. **Identifique as fronteiras primeiro**:
   - Mapeie endpoints HTTP/REST/GraphQL/gRPC, filas/eventos, schemas de banco de dados, pacotes/tipos compartilhados e variáveis de ambiente afetadas.
2. **Ordem de implementação por dependência**:
   - Sempre implemente de dentro para fora / do produtor para o consumidor:
     1. Schemas, migrations ou pacotes/contratos compartilhados
     2. Serviços produtores / Backend APIs / Workers
     3. Clientes consumidores / Frontend / Mobile / SDKs
3. **Sincronização de Contratos**:
   - Nunca altere o payload de uma API ou evento no projeto produtor sem verificar e atualizar todos os projetos consumidores mapeados em `.specify/memory/ecosystem-map.md`.
   - Documente os contratos alterados em `specs/<feature>/contracts/` durante a fase de `speckit-plan`.
