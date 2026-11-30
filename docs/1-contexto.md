# 1. Contexto

## Problema e público

Pequenas operações de expedição precisam saber se existe estoque suficiente, quanto custa
o frete e em que etapa está cada pedido. Registros separados favorecem vendas sem estoque
e dificultam acompanhar as mudanças de um pedido.

O RotaPedidos é destinado ao operador logístico de uma pequena operação local. O objetivo
é reunir estoque, frete e acompanhamento de pedidos em uma aplicação de terminal.

## Escopo implementado

- Repor e reservar estoque na criação de um pedido.
- Calcular frete econômico ou expresso.
- Criar, despachar, entregar e cancelar pedidos.
- Devolver o estoque quando um pedido pendente for cancelado.
- Impedir mudanças em pedidos entregues ou cancelados.
- Persistir os dados em SQLite e registrar histórico e notificações internas.

Cada pedido tem um SKU e uma quantidade. Pagamentos, integração com transportadoras,
envio real de e-mail, autenticação, múltiplos itens por pedido, interface web e implantação
distribuída ficam fora do escopo.

## Implementação e histórico

O [serviço de pedidos](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/application/service.py#L35-L53) calcula o frete e coordena a reserva de estoque,
as transições e os eventos com transações. A
[composição](https://github.com/DuhFr3itas/rota-pedidos/blob/7cecc477bb26374ef220620b1b7224cf4a41c066/app/bootstrap.py#L8-L13) conecta os três padrões à persistência SQLite.

A base de domínio e frete entrou no [PR #2](https://github.com/DuhFr3itas/rota-pedidos/pull/2),
a persistência, State e Observer no [PR #4](https://github.com/DuhFr3itas/rota-pedidos/pull/4)
e a integração com a CLI no [PR #5](https://github.com/DuhFr3itas/rota-pedidos/pull/5).
Os [testes](../tests/) verificam cálculos, regras de estado, persistência, eventos e rollback.
