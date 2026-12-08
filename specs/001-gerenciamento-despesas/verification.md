# Verificação das correções de 794d096

Execução em 8 de dezembro de 2026, no Windows com CPython 3.13.7. O limite de conversão decimal entre inteiros e strings do interpretador permaneceu em 4.300 dígitos.

## Suíte completa

`python -B -m unittest discover -s tests -v`, com `PYTHONPATH=src`. **44 testes passaram em 5,053 s.**

- **Concorrência.** Pausas controladas após a leitura do primeiro processo confirmaram que um segundo processo da CLI aguardou a transação. As combinações add/edit, edit/delete e delete/add preservaram as duas mutações.
- **Integridade.** Chaves JSON duplicadas, um inteiro JSON de 5.000 dígitos, aninhamento excessivo, UTF-8 malformado e substitutos Unicode isolados produziram erros explícitos. Os testes verificaram a preservação dos arquivos.
- **Persistência.** Foram exercitadas falhas na abertura do lock, na serialização, na criação, na codificação e sincronização do temporário e na substituição atômica. O arquivo confirmado permaneceu intacto. A falha de substituição deixou a CLI apta a executar a mutação seguinte.
- **Apresentação.** Listagem, total e subtotal exibiram os centavos exatos acima de 4.300 dígitos. A CLI também listou texto Unicode com a saída configurada para ASCII, escapando os caracteres que a codificação não representa.
- **Portabilidade e rastreabilidade.** A contenção de caminhos usa `pathlib` no teste. Os testes de serviço citam as regras de `Despesa` e `Período` em [data-model.md](data-model.md). A execução cobriu o lock do Windows. O caminho POSIX e o runtime mínimo Python 3.10 ficam por verificar.

## Cenários do quickstart

Os comandos da CLI rodaram em processos separados com um JSON isolado sob `.tmp/tests/`. A falha de substituição foi injetada na chamada à CLI.

| Cenário | Resultado |
|---|---|
| 1. Cadastrar e persistir | A ajuda e a listagem vazia responderam normalmente. Após reiniciar, o ID e todos os campos permaneceram iguais. |
| 2. Rejeitar entradas inválidas | Sete entradas retornaram código 2, com erro no campo correspondente e JSON idêntico byte a byte. |
| 3. Filtrar e resumir | Filtros individuais e combinados respeitaram as datas inclusivas e a normalização de categoria. Total de R$ 37,32, com subtotais de R$ 32,32 e R$ 5,00. A seleção vazia exibiu R$ 0,00. |
| 4. Editar e excluir | A edição de um campo preservou o ID e os outros campos. A edição inválida preservou o JSON. A exclusão atingiu apenas o ID selecionado. |
| 5. Somar valores exatos | Um valor de 4.500 dígitos foi listado. A soma com um centavo produziu total e subtotal de 4.501 dígitos, com centavos exatos. |
| 6. Simular falha de gravação | A CLI retornou código 2 e informou a falha. O arquivo continuou legível e nenhum temporário ficou na pasta. O SHA-256 permaneceu `982585fd9aee803ec7565f514fa3e0f2a78bc61cc7eaf93e87713b88a6bd6393`. |

A limitação sobre redirecionamento concorrente de caminhos consta no [quickstart](quickstart.md#data-file-selection). A T022 permanece aberta para o revisor independente.

## Regressões da revisão independente T022

Em 8 de dezembro de 2026, após corrigir os três achados sem alterar `review.md`, executei novamente `python -B -m unittest discover -s tests -v`, com `PYTHONPATH=src`, no Windows com CPython 3.13.7. **46 testes passaram em 5,503 s.** Os dois novos testes cobrem rejeição prévia da raiz e de diretório existente e a preservação simultânea das falhas de substituição e limpeza.

- **Caminhos de dados:** com raiz sintética criada sob `.tmp/tests/`, `resolve_data_path` e a CLI rejeitaram tanto a raiz quanto um diretório existente. A verificação confirmou ausência de arquivos `.lock` e `.tmp` dentro da raiz sintética após as tentativas.
- **Diagnóstico de persistência:** a injeção simultânea de falhas em `os.replace` e `Path.unlink` manteve os bytes do JSON confirmado e verificou que a mensagem contém as duas causas. O temporário residual foi observado dentro da fixture e removido pelo descarte da fixture.
- **Concorrência:** o escritor de teste agora pausa dentro de `os.replace`, com a transação ainda aberta. O segundo processo sinaliza imediatamente antes da chamada à primitiva de lock e permanece bloqueado até a liberação do primeiro; as combinações add/edit, edit/delete e delete/add passaram.
- **Quickstart:** executei os fluxos de lista vazia, cadastro e releitura em novo processo, rejeição de valor inválido, cadastro adicional, filtro por categoria/período, resumo (R$ 37,32 total), edição, exclusão e listagem final. A falha dupla de gravação foi coberta pela regressão de repositório, e a falha isolada de substituição permanece coberta pela suíte. Os dados manuais e o lock ficaram em `.tmp/tests/` e foram removidos.

A T022 continua pendente para revisão independente.
