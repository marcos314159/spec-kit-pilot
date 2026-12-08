# Spec Kit Pilot — Agentic Development Workflow

> Estudo de caso de desenvolvimento orientado a especificações (Spec-Driven Development), com agentes de IA, revisão independente e supervisão humana.

**Piloto concluído** · **Python 3.10+** · **46 testes aprovados** · **Sem dependências externas da aplicação**

## Objetivo

Este repositório é um projeto piloto da iniciativa [Agentic Development Workflow](https://github.com/marcos314159/agentic-dev-workflow), uma infraestrutura experimental para organizar o trabalho de agentes de desenvolvimento com governança, escopo delimitado, evidências verificáveis e revisão independente.

A aplicação escolhida foi um gerenciador de despesas pessoais via linha de comando. Seu escopo é propositalmente pequeno: o objetivo central é avaliar o processo de engenharia de software, desde os requisitos até o aceite, e não construir um produto financeiro completo.

Neste piloto, as práticas de governança e revisão da Foundation foram aplicadas em conjunto com o [GitHub Spec Kit v1.4.4](https://github.com/github/spec-kit/tree/v1.4.4). As sessões foram coordenadas manualmente com apoio do Orca, usando GitHub Copilot e Codex. A transferência de contexto ocorreu por meio de artefatos versionados. A integração automática com o orquestrador da Foundation e a delegação autônoma entre agentes não fazem parte desta entrega.

## Processo de desenvolvimento

```mermaid
flowchart TD
    A["Constituição e requisitos"] --> B["Especificação e esclarecimentos"]
    B --> C["Plano técnico e tarefas"]
    C --> D["Análise de consistência"]
    D --> E["Implementação"]
    E --> F["Testes e evidências"]
    F --> G["Goldfish: revisão independente"]
    G --> H{"Defeitos impeditivos?"}
    H -->|Sim| I["Correções e testes de regressão"]
    I --> F
    H -->|Não| J["Converge: cobertura do escopo"]
    J --> K["Aceite do piloto"]
```

| Papel | Responsabilidade |
| --- | --- |
| Operador humano | Define objetivos, autoriza operações sensíveis, coordena as sessões e decide sobre a entrega. |
| Planejamento | Transforma a intenção em requisitos verificáveis, decisões técnicas e tarefas rastreáveis. |
| Developer | Implementa e corrige o código, executa testes e registra evidências. |
| Goldfish | Avalia a implementação em sessão independente, forma um parecer antes de consultar as justificativas do implementador e verifica regressões. |
| Converge | Compara a implementação final com o escopo definido, sem acrescentar melhorias opcionais como requisitos. |

O processo incluiu a troca de modelos conforme a dificuldade das tarefas e novas rodadas de revisão após correções. O trabalho não foi aceito apenas porque os testes existentes passaram.

## Resultados

| Indicador | Resultado final |
| --- | ---: |
| Requisitos funcionais | 15/15 |
| Critérios de sucesso implementáveis | 4/4 |
| Cenários de aceitação | 14/14 |
| Tarefas concluídas | 22/22 |
| Princípios constitucionais | 5/5 |
| Testes automatizados | 46/46 |
| Lacunas acionáveis na convergência final | 0 |

Os testes finais foram executados no Windows com CPython 3.13.7. As métricas de convergência resultam da avaliação estática dos artefatos e da implementação, e não de uma medição de cobertura de linhas de código.

### O que a revisão independente demonstrou

- Identificou perda de atualizações em mutações concorrentes, mesmo quando a suíte inicial passava.
- Detectou uma violação da fronteira do workspace introduzida durante a implementação do lock.
- Identificou problemas de precisão monetária na apresentação de valores extremos, integridade de JSON, Unicode e diagnóstico de falhas.
- Verificou correções com dados sintéticos, falhas injetadas e testes de regressão.
- Confirmou a sensibilidade do teste de concorrência ao introduzir deliberadamente uma liberação prematura da trava em uma cópia descartável.

O histórico preserva a [implementação inicial](https://github.com/marcos314159/spec-kit-pilot/commit/794d096), a [primeira rodada de correções](https://github.com/marcos314159/spec-kit-pilot/commit/1cd352a), as [correções finais](https://github.com/marcos314159/spec-kit-pilot/commit/5910794) e o [aceite independente](https://github.com/marcos314159/spec-kit-pilot/commit/22af932). O [parecer final](specs/001-gerenciamento-despesas/review.md) registra também os achados que impediram aprovações anteriores.

## Aplicação de demonstração

CLI para cadastrar, consultar, filtrar, editar e excluir despesas, além de calcular totais e subtotais por categoria.

- Biblioteca padrão do Python, sem instalação de pacotes.
- Valores monetários validados com `Decimal` e agregados em centavos inteiros.
- Persistência local em JSON, com substituição atômica e lock entre processos para mutações.
- Validação de entradas e mensagens explícitas de erro.
- Dados e arquivos de teste restritos ao workspace nos cenários verificados.

### Executar

Requer Python 3.10 ou superior. Na raiz do repositório, em PowerShell:

```powershell
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
python -B -m despesas --help

python -B -m despesas add --amount 12.30 --description "Café" --category "Alimentação" --date 2026-12-08
python -B -m despesas list
python -B -m despesas summary
```

Os dados são armazenados por padrão em `.data/despesas.json`, que não é versionado. Para usar outro arquivo dentro do workspace, informe a opção global `--data-file PATH` antes do comando.

Exemplo de teste automatizado:

```powershell
python -B -m unittest discover -s tests -v
```

Consulte o [quickstart](specs/001-gerenciamento-despesas/quickstart.md) para o contrato completo da CLI e os cenários de validação. A execução da aplicação e da suíte não exige instalar Spec Kit, Codex, Copilot ou Orca.

## Evidências e rastreabilidade

| Artefato | Conteúdo |
| --- | --- |
| [Constituição](.specify/memory/constitution.md) | Princípios, restrições e critérios de revisão. |
| [Especificação](specs/001-gerenciamento-despesas/spec.md) | Histórias, requisitos e critérios de aceitação. |
| [Plano](specs/001-gerenciamento-despesas/plan.md) | Arquitetura e decisões técnicas. |
| [Modelo de dados](specs/001-gerenciamento-despesas/data-model.md) | Entidades e regras de validação. |
| [Tarefas](specs/001-gerenciamento-despesas/tasks.md) | Checklist de implementação e aceite. |
| [Verificação](specs/001-gerenciamento-despesas/verification.md) | Evidências produzidas pelo implementador. |
| [Revisão independente](specs/001-gerenciamento-despesas/review.md) | Pareceres, achados, reproduções e limitações. |
| [Código](src/despesas/) e [testes](tests/) | Implementação e regressões automatizadas. |

## Organização do repositório

```text
.agents/skills/     # Skills do Spec Kit
.specify/           # Constituição, templates e scripts auxiliares
specs/              # Especificação, plano, tarefas e evidências
src/despesas/       # Código da aplicação
tests/              # Testes automatizados
```

Os arquivos Python e PowerShell em `.specify/scripts/` são auxiliares distribuídos pelo Spec Kit, preservados para manter o contexto do piloto. Não são parte do código da aplicação.

## Limitações e próximos passos

Este é um piloto de engenharia, não uma aplicação financeira pronta para produção. A ramificação POSIX do lock e a versão mínima Python 3.10 não foram validadas diretamente; a contenção de caminhos pressupõe um workspace controlado pelo usuário. Uma interrupção simulada durante a substituição do JSON pode deixar um arquivo temporário residual, embora os dados confirmados tenham permanecido intactos no ensaio.

A próxima etapa da iniciativa Agentic Development Workflow é automatizar a coordenação, a delegação, o handoff e os ciclos de revisão, preservando as restrições de segurança e a aprovação humana. Este repositório registra a validação manual do processo que servirá como referência para essa evolução.

## Créditos e licença de terceiros

As skills, os scripts, os templates e demais artefatos distribuídos pelo GitHub Spec Kit são provenientes da versão [v1.4.4](https://github.com/github/spec-kit/tree/v1.4.4), sob licença MIT. Os avisos abaixo se aplicam ao material de terceiros, sem estabelecer uma licença para o restante deste repositório.

<details>
<summary>Licença MIT do GitHub Spec Kit</summary>

```text
MIT License

Copyright GitHub, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>
