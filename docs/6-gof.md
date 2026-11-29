# 6. Padrões GoF

O projeto prevê três padrões comportamentais. Cada explicação fica em um arquivo próprio
para que os integrantes possam acrescentar código, testes e documentação em seus PRs.

| Padrão | Problema tratado | Documentação e situação |
| --- | --- | --- |
| Strategy | Selecionar a fórmula de frete pela modalidade | [Implementação de frete](padroes/strategy.md) |
| State | Definir as ações permitidas em cada estado do pedido | A adicionar com o módulo de estados |
| Observer | Distribuir eventos para auditoria e notificações internas | A adicionar com o módulo de eventos |

Ao integrar State e Observer, seus responsáveis devem criar `padroes/state.md` e
`padroes/observer.md` e incluir os links nesta tabela. As páginas devem explicar o problema,
os participantes, os benefícios, os custos e os testes da implementação correspondente.
