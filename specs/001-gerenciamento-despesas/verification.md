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
