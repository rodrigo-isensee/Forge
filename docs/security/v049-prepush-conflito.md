---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-conflito
commit: df629bbb7c115debac8971a3159bc5c78bb15351
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049-prepush-conflito (E1.3085, 1.ª rodada)

Gatilhos: controle do Forge (proposta de patch ao `.githooks/pre-push`, que o dono aplica), lista de citações conferidas pela segurança (`tests/test_reval_delta.py`, C-2).

Diff lido inteiro: `4b9cdc02..df629bbb` (6 arquivos: `bin/forge-testes`, `changelog.d/`, `docs/propostas/v049-prepush-conflito.patch`, `tests/mutantes/`, `tests/test_prepush_conflito.py`, `tests/test_reval_delta.py`). O hook em vigor não muda nesta branch; o patch aplica limpo nele (`git apply --check`).

**Afrouxamento real: não há.** O patch só acrescenta uma linha fixa no stderr; nenhum bloqueio sai, nenhuma saída muda:
- `conflito_com_develop` (patch, linhas 13-25) sempre retorna 0 e o retorno não é lido; o hook não usa `set -e`, e a chamada fica depois das checagens baratas (que já saíram com 1 se reprovaram) e antes do `exit 0` do ENVIO-LEVE, sem tocar a decisão de nenhum dos dois.
- Variáveis da função são `local` (`envio ponta ref rc`): não sobrescrevem `envios`, `ref` nem `rc` do resto do hook.
- O aviso é texto literal, sem interpolar ref nem sha: nada vindo da branch chega ao terminal.
- `envios` só guarda envio com sha local não nulo (`.githooks/pre-push:142`); remoção de ref não entra; tag e ref fora de `refs/heads/` são puladas; base ausente, históricos sem base comum ou git sem `--write-tree` dão saída diferente de 1 e ficam calados (provado por `Silencio`, 3 testes).
- `test_sem_conflito_nenhuma_linha_nova` prova que, sem conflito, o hook remendado imprime o mesmo que o de hoje (números à parte).

Superfície nova de execução: nenhuma. O `git merge-tree` só roda drivers de mescla definidos na configuração local do usuário; um `.gitattributes` vindo da branch não define comando. O `$base_dev` sai do `rev-parse --verify` (`.githooks/pre-push:272`) e a ponta vem do stdin que o git entrega ao hook; quem controla esse stdin já controla o hook, então a ausência de `--end-of-options` (que a catraca de abertura de PR usa) não é explorável aqui. Custo: o merge-tree da branch real contra a `origin/develop` levou 0,008 s.

Citação nova em `tests/test_reval_delta.py:142`: `("bin/forge-testes", "docs/propostas/")` passa de 1 para 2 linhas, motivo `nome`. Conferido: o `bin/forge-testes` cita `docs/propostas/` em exatamente 2 linhas (`:310` e `:311`), as duas como regex do mapa caminho-para-teste; ele não lê o conteúdo da proposta. A linha nova só acrescenta `test_prepush_conflito` aos testes rodados quando o patch muda (mais teste, nunca menos). Classificação correta, igual à da k152 na linha anterior.

Teste e mutantes: o teste roda o hook numa cópia temporária com ambiente git limpo (`sem_git_herdado`, config global nula, sem prompt), `HOME`, `TMPDIR` e `XDG_RUNTIME_DIR` dentro da pasta temporária e timeout de 120 s; o `git apply` só toca `.githooks/pre-push` da cópia. As seis guardas de `tests/mutantes/v049-prepush-conflito-aviso.json` (base ausente, só `refs/heads/`, rc real do merge-tree, só a saída 1 avisa, o conflito avisa, a linha sai) têm teste que as mata; o job de mutação do diff está verde.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado: `tests.test_prepush_conflito` e `tests.test_reval_delta` (15 testes, OK); `git apply --check` do patch no hook em vigor (aplica). CI do head `df629bbb` (run 50630587373, `headSha` conferido): suíte (partes 1 a 10), baterias, instalação, catraca, mutação e teto de pulados verdes; só `bateria (espera parecer)` pendente, que depende deste parecer. Sem varredura de segredo nem de dependência: o diff não traz dependência nem configuração.
