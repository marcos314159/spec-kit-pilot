# Feature Specification: Gerenciamento de Despesas Pessoais

**Feature Branch**: `001-gerenciamento-despesas`

**Created**: 2026-12-02

**Status**: Draft

**Input**: User description: "Desenvolver uma aplicação de linha de comando para gerenciamento de despesas pessoais. O usuário deve conseguir registrar despesas com valor, descrição, categoria e data, consultar despesas registradas, filtrar registros por categoria e período, editar e excluir despesas e visualizar resumos de gastos. Os dados devem persistir entre execuções. Entradas inválidas devem ser tratadas adequadamente, e operações malsucedidas não devem causar perda ou corrupção dos registros existentes. O projeto deve respeitar a constituição existente."

## Clarifications

### Session 2026-12-04

- Q: Como o usuário deve identificar uma despesa específica para editá-la ou excluí-la? → A: Cada despesa recebe um identificador único, exibido nas consultas e usado para edição e exclusão.
- Q: Qual precisão e faixa são aceitas para valores monetários? → A: Valores devem ser finitos, estritamente positivos e ter no máximo duas casas decimais; precisão superior é rejeitada sem arredondamento.
- Q: Como categorias são comparadas em filtros e agrupamentos? → A: Diferenças entre maiúsculas e minúsculas e espaços nas extremidades são desconsideradas.
- Q: Como campos não informados em uma edição são tratados? → A: A edição altera individualmente qualquer campo informado e preserva os demais.
- Q: Como medir o sucesso de registro e consulta no piloto? → A: Em todos os casos funcionais verificados, uma despesa válida registrada deve ser consultável com os dados e identificador corretos.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Registrar e consultar despesas (Priority: P1)

Como pessoa que acompanha seus gastos, quero registrar despesas e consultar os registros para manter um histórico confiável das minhas compras e pagamentos.

**Why this priority**: O registro e a consulta formam a base do gerenciamento de despesas e entregam valor mesmo sem filtros ou resumos.

**Independent Test**: Registrar uma despesa válida, consultar a lista e confirmar que todos os dados informados aparecem corretamente; encerrar e iniciar novamente a aplicação e confirmar que o registro continua disponível.

**Acceptance Scenarios**:

1. **Given** que não há despesas registradas, **When** o usuário informa valor, descrição, categoria e data válidos, **Then** a despesa é registrada e pode ser consultada.
2. **Given** que há despesas registradas, **When** o usuário consulta os registros, **Then** cada registro apresenta identificador único, valor, descrição, categoria e data.
3. **Given** que uma despesa foi registrada, **When** a aplicação é encerrada e iniciada novamente, **Then** a despesa permanece disponível.
4. **Given** que o usuário informa dados inválidos ao registrar uma despesa, **When** tenta concluir o registro, **Then** recebe uma indicação compreensível do problema e os registros anteriores permanecem intactos.
5. **Given** que o usuário informa valor infinito, não finito ou com mais de duas casas decimais, **When** tenta registrar a despesa, **Then** o valor é rejeitado sem arredondamento e nenhum registro existente é alterado.

---

### User Story 2 - Filtrar despesas e visualizar resumos (Priority: P2)

Como pessoa que acompanha seus gastos, quero filtrar despesas por categoria e período e ver resumos para entender onde e quando gasto.

**Why this priority**: A análise depende de registros existentes, mas permite transformar o histórico em informação útil para decisões pessoais.

**Independent Test**: Com despesas de categorias e datas variadas, filtrar por cada critério e confirmar os resultados; consultar um resumo e comparar seus totais com os registros correspondentes.

**Acceptance Scenarios**:

1. **Given** que há despesas em categorias definidas pelo usuário, **When** o usuário filtra por uma categoria, **Then** são exibidas somente despesas daquela categoria.
2. **Given** que há despesas em diferentes datas, **When** o usuário filtra por um período, **Then** são exibidas somente despesas dentro do período informado, incluindo as datas inicial e final.
3. **Given** que há despesas no conjunto consultado, **When** o usuário solicita um resumo, **Then** recebe o total gasto e os totais agrupados por categoria para o conjunto ou período selecionado.
4. **Given** que nenhum registro corresponde a um filtro ou período, **When** o usuário consulta resultados ou resumo, **Then** recebe uma resposta clara indicando que não há despesas correspondentes e o total é zero.
5. **Given** que despesas têm categorias com diferenças apenas de maiúsculas/minúsculas ou espaços nas extremidades, **When** o usuário filtra ou solicita um resumo agrupado por categoria, **Then** essas categorias são tratadas como iguais.

---

### User Story 3 - Corrigir e remover despesas (Priority: P3)

Como pessoa que acompanha seus gastos, quero editar ou excluir uma despesa para corrigir erros e manter meu histórico atualizado.

**Why this priority**: A manutenção torna o histórico mais confiável ao longo do tempo, depois que os fluxos de registro e consulta estão disponíveis.

**Independent Test**: Alterar os campos de uma despesa existente e confirmar a atualização; excluir outra despesa e confirmar que ela não aparece mais, enquanto os demais registros continuam disponíveis.

**Acceptance Scenarios**:

1. **Given** que o usuário informa o identificador único de uma despesa existente e um ou mais campos válidos, **When** solicita a edição, **Then** somente os campos informados são alterados e os demais permanecem iguais.
2. **Given** que o usuário informa o identificador único de uma despesa existente, **When** a exclui, **Then** ela deixa de aparecer nas consultas e nos resumos seguintes.
3. **Given** que o usuário tenta editar uma despesa com dados inválidos, **When** a alteração é rejeitada, **Then** os dados anteriormente salvos permanecem intactos.
4. **Given** que o usuário tenta editar ou excluir uma despesa inexistente, **When** a operação é solicitada, **Then** recebe uma indicação clara de que nenhum registro foi alterado.

### Edge Cases

- Valor ausente, zero, negativo ou em formato inválido deve ser rejeitado sem alterar registros existentes.
- Valor não finito ou com mais de duas casas decimais deve ser rejeitado sem arredondamento e sem alterar registros existentes.
- Descrição ou categoria vazia deve ser rejeitada.
- Diferenças de maiúsculas/minúsculas e espaços nas extremidades do nome da categoria não criam categorias distintas durante filtragens ou agrupamentos.
- Uma edição que informa apenas alguns campos deve preservar os valores atuais dos campos não informados; se um campo informado for inválido, a despesa deve permanecer integralmente inalterada.
- Data inválida, incluindo uma data inexistente no calendário, deve ser rejeitada.
- Período com data inicial posterior à data final deve ser rejeitado com indicação do problema.
- Filtro sem correspondências deve apresentar resultado vazio sem ser tratado como falha.
- Falha ao concluir uma operação de gravação deve ser comunicada e não pode deixar registros parcialmente alterados nem danificar registros previamente válidos.
- Consulta e resumo sem registros devem informar claramente que não há dados e apresentar total zero quando aplicável.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O usuário MUST poder registrar uma despesa informando valor, descrição, categoria e data.
- **FR-002**: O sistema MUST rejeitar valores ausentes, não numéricos, não finitos, iguais ou inferiores a zero, e valores com mais de duas casas decimais; não deve arredondar silenciosamente valores rejeitados.
- **FR-003**: O sistema MUST rejeitar descrição ou categoria vazia e data inválida, explicando o campo que precisa ser corrigido.
- **FR-004**: O usuário MUST poder consultar todas as despesas registradas com seus identificadores únicos, valores, descrições, categorias e datas.
- **FR-005**: O usuário MUST poder filtrar despesas por categoria e por período, individualmente ou em conjunto; a comparação de categorias MUST desconsiderar diferenças entre maiúsculas e minúsculas e espaços nas extremidades.
- **FR-006**: Os limites inicial e final do período informado MUST ser incluídos nos resultados.
- **FR-007**: O usuário MUST poder editar individualmente qualquer campo de uma despesa existente informando seu identificador único; campos não informados MUST permanecer inalterados, e dados inválidos MUST ser rejeitados sem alterar nenhum dado atual da despesa.
- **FR-008**: O usuário MUST poder excluir uma despesa existente informando seu identificador único, sem afetar as demais despesas.
- **FR-009**: O sistema MUST informar claramente quando uma edição ou exclusão não encontrar a despesa solicitada.
- **FR-010**: O usuário MUST poder visualizar o total de gastos e totais agrupados por categoria para os registros consultados ou período selecionado; categorias equivalentes após desconsiderar maiúsculas/minúsculas e espaços nas extremidades MUST aparecer como um único grupo.
- **FR-011**: O sistema MUST persistir despesas entre execuções, de modo que registros confirmados permaneçam disponíveis após reiniciar a aplicação.
- **FR-012**: O sistema MUST comunicar operações malsucedidas; falhas não podem causar perda, corrupção ou alteração parcial dos registros existentes.
- **FR-013**: O sistema MUST indicar quando uma consulta filtrada não encontra correspondências e apresentar total zero para um resumo sem despesas.
- **FR-014**: O sistema MUST aceitar e apresentar valores exclusivamente em reais brasileiros (BRL).
- **FR-015**: O usuário MUST poder definir livremente o nome da categoria ao registrar ou editar uma despesa; o sistema não pode limitar a escolha a uma lista predefinida.

### Key Entities *(include if data involved)*

- **Despesa**: Um gasto pessoal registrado pelo usuário, com identificador único, valor, descrição, categoria e data. O identificador permanece associado à despesa durante sua edição.
- **Categoria**: Classificação com nome definido livremente pelo usuário, associada a despesas e utilizada para filtrar e agrupar os gastos.
- **Período**: Intervalo definido por uma data inicial e uma data final, usado para filtrar despesas e delimitar resumos.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Em todos os casos funcionais verificados no piloto, uma despesa válida registrada pode ser consultada com seu identificador único, valor, descrição, categoria e data corretos.
- **SC-002**: Em uma avaliação com conjunto conhecido de despesas, 100% dos resultados de filtros e totais apresentados correspondem aos registros que satisfazem os critérios informados.
- **SC-003**: Em 100% dos casos avaliados de reinício da aplicação, despesas confirmadas anteriormente continuam disponíveis e sem alteração de seus dados.
- **SC-004**: Em 100% dos casos avaliados de entrada inválida ou operação malsucedida, os registros válidos anteriores permanecem íntegros e o usuário recebe uma explicação compreensível.

## Assumptions

- A aplicação é destinada a uma única pessoa usuária e ao gerenciamento local das próprias despesas; colaboração entre usuários e sincronização entre dispositivos não fazem parte do escopo descrito.
- O usuário informa a data da despesa; não há necessidade de integração automática com bancos, cartões ou outros serviços.
- O período de filtro usa datas inicial e final inclusivas.
- Um resumo inclui o total geral e a distribuição dos totais por categoria dentro dos registros consultados ou do período selecionado.
- Cada despesa possui valor finito, estritamente positivo e com no máximo duas casas decimais; receitas, transferências, orçamentos e planejamento financeiro estão fora do escopo.
- Todos os valores são expressos em reais brasileiros (BRL); não há conversão ou suporte a outras moedas.
- Categorias são rótulos definidos livremente pelo usuário no registro ou edição de despesas, sem catálogo predefinido. Filtragens e agrupamentos ignoram diferenças entre maiúsculas/minúsculas e espaços nas extremidades.


