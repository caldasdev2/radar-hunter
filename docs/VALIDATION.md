# Registro de validação — 2026-12-13

## Resultado
- Testes automatizados em Python 3.11 e 3.12: aprovados.
- Teste de integração local: cadastro, sincronização HTTP com transporte simulado, deduplicação, mudança de preço, histórico, intervalo mínimo, erros de fonte e resposta inválida.
- Evidência: https://github.com/caldasdev2/radar-hunter/actions/runs/49134415268

## Fonte real
Pelando publicou links RSS oficiais: https://www.pelando.com.br/d/super-atualiza-o-pr-black-friday-5942
A tentativa de abrir o feed de recentes por consulta web não retornou XML. A tentativa de conexão no ambiente local falhou na resolução DNS. Isso não demonstra que o feed está fora do ar; a coleta real permanece não validada.

Próximo teste: executar o backend em ambiente com rede, usando o URL oficial autorizado completo, registrar status HTTP, quantidade de itens e preços explicitamente presentes, sem expor identificadores ou credenciais. Não afirmar preços verificados no checkout. Não há validação de Amazon, Mercado Livre, agendamento contínuo ou segurança de produção.
