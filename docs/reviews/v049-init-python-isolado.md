---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-init-python-isolado
commit: 09a604c8df1b0e8585b9a2b99ae3306bc888f9e2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049, E1.3463 (PR 1681), todo `python3` do `forge-init` isolado

## Achados
- A1 (recomendado) tests/test_forge.py:1007 · O teste estrutural só vê `python3` seguido de espaço na mesma linha. Chamada nova `python3<<'PY'`, `| python3` no fim da linha ou `"python3" -c` passa sem `-I` (sonda). Hoje não há nenhuma assim. Sugestão: casar `python3` seguido de qualquer coisa que não seja ` -I `.

## Parecer
Aprovado. Afrouxamento real: não. O `-I` só restringe o que o Python carrega; nenhum teste, regra ou trava existente mudou, e o diff só acrescenta testes.

- ci: 09a604c8df1b0e8585b9a2b99ae3306bc888f9e2 verde

Lido no `gh pr checks 1681`: as 10 partes da suíte, a instalação no Python 3.14, as verificações longas e a mutação da spec do diff passaram; só `bateria (espera parecer)` está pendente.

### Dependência do que o `-I` corta
Nenhuma. Lidas as 9 chamadas do `bin/forge-init` (7 mudadas, 2 que já tinham `-I`):
- Só importam a biblioteca padrão (`copy`, `json`, `os`, `pathlib`, `re`, `shlex`, `sys`); nada da pasta corrente, do `PYTHONPATH` nem de pacote do usuário.
- Os caminhos chegam por argumento, a partir de `$raiz_forge`, `$destino` (os dois absolutos) e `$HOME`.
- O `sandbox_pronto` lê `GH_TOKEN` e `GIT_CONFIG_COUNT` de `os.environ`, que o `-I` não toca: ele só ignora as variáveis `PYTHON*`.
- Leitura e escrita declaram `encoding="utf-8"` ou são em bytes. A exceção já existia: a versão do plugin (linha 250) abre o `plugin.json` na codificação do sistema; em `POSIX` a versão saiu igual à da base.
- Comparação à mão, projeto novo com nome acentuado, em `C.UTF-8` e em `POSIX`: o script da base e o do head geram 45 arquivos idênticos, com saída 0.

### O teste estrutural pega chamada nova sem `-I`
Sim, nas formas que o script usa. Sonda com o filtro do teste sobre o arquivo mais uma linha nova:
- Reprovadas, como devem: `python3 - "$a" <<'PY'`, `$(python3 -c ...)`, caminho absoluto, `python3.12 -c`, `python3 -m`, `python3 \` e a segunda chamada na linha de uma já isolada.
- Escapam as três formas do A1. As duas que leem o código da entrada padrão importaram um `copy.py` plantado na sonda. Não bloqueia: nenhuma existe no script, e o mínimo de 9 chamadas segura a troca das atuais para essas formas.
- Reprova também `python3 -Ic` e `python3  -I` com dois espaços: falso vermelho, para o lado seguro.

### O que mais foi conferido
- `tests.test_forge.ForgeInit`, à mão no head: 18 testes, OK.
- Os testes de ataque têm controle: provam antes que a armadilha pega um `python3` sem `-I`, e só então exigem que o `forge-init` não a acione.
- Um mutante por chamada mudada, 7 de 7, mortos no CI.
- Tamanho: 7 linhas de código, um comportamento só. Fragmento de changelog presente; commit claro.
- Fora do alcance, como o PR declara: os links simbólicos do destino, a outra fatia do cartão.
