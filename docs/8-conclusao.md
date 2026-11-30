# 8. Conclusão

A implementação reúne reserva de estoque, cálculo de frete, estados de pedido e histórico em um fluxo transacional. Os dez testes automatizados passaram localmente, incluindo falhas e rollback. Também foi executado o fluxo CLI de criação, despacho, entrega e verificação do banco.

O desenho em camadas torna as regras acessíveis sem depender do SQLite, e Strategy, State e Observer resolvem problemas concretos. Por outro lado, a quantidade de classes aumenta; os observadores síncronos podem prolongar a transação e SQLite limita gravações concorrentes. O Ruff não foi executado no ambiente de preparação por indisponibilidade de instalação; o resultado da CI real e o benchmark proposto ainda precisam ser verificados. Não há histórico colaborativo simulado.

Em uma evolução, seria útil adicionar pedidos com múltiplos itens, autenticação, testes concorrentes, medição de latência e uma interface web. Se o volume exigisse múltiplos escritores, reavaliaríamos o banco; se houvesse comunicação externa, estudaríamos outbox e entrega idempotente.

## Referências

- ISO/IEC. *ISO/IEC 25010:2023 — Product quality model*. 2023. https://www.iso.org/standard/78176.html
- SHVETS, Alexander / Refactoring Guru. *Padrões de Projeto*. s.d. https://refactoring.guru/pt-br/design-patterns
- SHVETS, Alexander / Refactoring Guru. *Code Smells*. s.d. https://refactoring.guru/refactoring/smells
- Python Software Foundation. *Python 3.11 Documentation: sqlite3 e unittest*. 2022, documentação mantida. https://docs.python.org/3.11/library/sqlite3.html e https://docs.python.org/3.11/library/unittest.html
- Astral. *Ruff documentation*. s.d. https://docs.astral.sh/ruff/
- BROWN, Simon. *The C4 model for visualising software architecture*. s.d. https://c4model.com/