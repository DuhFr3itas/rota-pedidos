# 1. Contexto

## Problema e público

Pequenas operações de expedição precisam saber se existe estoque suficiente, quanto custa
o frete e em que etapa está cada pedido. Registros separados favorecem vendas sem estoque
e dificultam acompanhar as mudanças de um pedido.

O RotaPedidos é destinado ao operador logístico de uma pequena operação local. O objetivo
é reunir estoque, frete e acompanhamento de pedidos em uma aplicação de terminal.

## Escopo previsto

- Repor e reservar estoque na criação de um pedido.
- Calcular frete econômico ou expresso.
- Criar, despachar, entregar e cancelar pedidos.
- Devolver o estoque quando um pedido pendente for cancelado.
- Impedir mudanças em pedidos entregues ou cancelados.
- Persistir os dados em SQLite e registrar histórico e notificações internas.

Cada pedido terá um SKU e uma quantidade. Pagamentos, integração com transportadoras,
envio real de e-mail, autenticação, múltiplos itens por pedido, interface web e implantação
distribuída ficam fora do escopo.

## Etapa implementada

O repositório contém os [modelos de pedido e evento](../app/domain/models.py), os
[contratos da aplicação](../app/application/ports.py) e o
[cálculo das duas modalidades de frete](../app/domain/shipping.py).
Os [testes de frete](../tests/test_shipping.py) verificam os valores e a rejeição de entradas
inválidas sem depender de banco ou terminal.

As demais funcionalidades do escopo serão adicionadas em PRs próprios. A aplicação de
terminal completa ainda não está disponível nesta etapa.
