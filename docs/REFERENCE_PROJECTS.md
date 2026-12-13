# Referências avaliadas

Consulta feita em 10 de dezembro de 2026. A licença indicada é a licença declarada pelo repositório; componentes e dependências próprios também precisam de revisão antes de qualquer cópia.

| Projeto | Licença declarada | Módulos úteis | Decisão para o Radar Hunter |
| --- | --- | --- | --- |
| [PriceStalker](https://github.com/mikeknight85/PriceStalker) | MIT | Adaptadores por loja, seletores por domínio, histórico de preço e estoque, notificações e coletor de navegador opcional. | Referência principal para a arquitetura de conectores. Código ainda não copiado; se isso mudar, preservar avisos e licença MIT e revisar dependências. |
| [changedetection.io](https://github.com/dgtlmoon/changedetection.io) | Apache-2.0 | Comparação de mudanças, seletores CSS/XPath, feeds JSON, detecção de preço/estoque e muitos destinos de notificação. | Referência para filtros e sinais de mudança. Não substitui o modelo de oferta e comparação entre lojas. |
| [Price Pulse](https://github.com/Muky-dev/price-pulse) | MIT | Monorepo de API e aplicação web, arquitetura separada por serviços. | Referência de organização. O README o descreve como base leve e extensível; revisar o código e maturidade antes de reutilizar componentes. |
| [sonoyumi/price-tracker](https://github.com/sonoyumi/price-tracker) | MIT | Parser JSON-LD/CSS, SQLite, histórico, pausas por site, repetição com backoff, Telegram e exportação CSV. | Referência de menor porte para coleta cuidadosa e histórico. |
| [Centsible](https://github.com/aloglu/centsible) | MIT | Histórico, preço-alvo e alertas por Discord ou Telegram. | Candidato para comparar regras de alerta; revisar o código diretamente antes de copiar trechos. |
| [PriceBuddy](https://github.com/jez500/pricebuddy) | GPL-3.0 | Comparação multi-loja, histórico, estoque, regras de alerta, interface, API, CLI e extensão de navegador. | Referência funcional. Não copiar código para o núcleo atual; a GPL-3.0 exige análise de distribuição e obrigações de copyleft. |
| [Dataprice](https://github.com/Glitchero/dataprice) | Apache-2.0 | Tarefas de coleta, matching de nomes, matriz de preços e exportação. | Apenas referência histórica: o README documenta Java 8, PhantomJS e MySQL 5.7. Não usar como fundação. |
| [Arcralius/price-tracker](https://github.com/Arcralius/price-tracker) | Não confirmada nesta revisão | Worker separado, histórico PostgreSQL e adaptadores para páginas de produto. | Estudar a arquitetura; não copiar código até conferir o arquivo de licença no repositório. |
| [devoidx/price-tracker](https://github.com/devoidx/price-tracker) | Não confirmada nesta revisão | FastAPI, React, fontes múltiplas e histórico gráfico. | Candidato técnico; requer auditoria de licença e revisão direta do código. |
| [furey/price-tracker](https://github.com/furey/price-tracker) | MIT indicada na página do repositório | Monitor de preços auto-hospedado e alertas por alvo. | Candidato de referência; revisar arquivos e dependências se algum componente for adotado. |

## Sobre o RSS do Pelando

O Pelando publica RSS para Destaques, Mais Quentes e Recentes. Os links oficiais encontrados têm os caminhos /rss/highlights, /rss/hot e /rss/recents e incluem um parâmetro de identificador na página consultada. Por isso o conector recebe a URL completa copiada do feed e não remove parâmetros. A página de origem confirma a existência das três modalidades: https://www.pelando.com.br/d/super-atualiza-o-pr-black-friday-5942

## Política de reutilização

Nenhum trecho desses projetos foi copiado nesta primeira entrega. As referências servem para orientar a implementação autoral. Antes de importar qualquer código, revisar a licença do repositório, a licença de cada dependência, os avisos de terceiros e a compatibilidade com o modelo de distribuição pretendido.

Licença de software não concede autorização para coletar dados de uma loja. Cada conector deve usar fontes autorizadas e respeitar termos, limites de acesso e frequência publicados pelo provedor.