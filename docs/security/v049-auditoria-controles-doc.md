---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-controles-doc
commit: b78342772f1e5d7ec4ddda10b519016488b75582
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (PR 1413, E1.1616)

Escopo: `docs/avaliacoes/auditoria-controles-2611.md` (82 linhas), `docs/avaliacoes/auditoria-controles-2611-conferencia.md` (84 linhas) e `changelog.d/v049-auditoria-controles-doc.md` (2 linhas), de `711643cd` a `b7834277` (classe T, só documento).

## Gatilhos
Gatilhos: nenhum no código; documento que recomenda afrouxar controles do Forge (só descreve, não muda).

- ci: b78342772f1e5d7ec4ddda10b519016488b75582 verde
- CI run 49012447164 no `b7834277` (suíte 1 a 10, baterias, instalação, teto de pulados) verde; catraca runs 49013026105 e 49012447165 verdes. O head do PR (`0e242d34`) só acrescenta `docs/reviews/v049-auditoria-controles-doc.md` (`9b17bd56`) e `docs/qa/v049-auditoria-controles-doc.md` (`0e242d34`): `git diff b7834277 0e242d34` fora desses dois arquivos é vazio, então os três itens revisados são os do head.

## Conferência
- Arquivos do PR (`gh pr diff 1413 --name-only`): os três itens e os pareceres de review e QA. Nenhum hook, `bin/`, `.githooks/`, workflow, teste nem `tests/config.json`.
- Varredura `grep -nEi` nos três itens, sem resultado em:
  - segredo, token e chave: `gh[pousr]_[A-Za-z0-9]{20,}`, `github_pat_`, `sk-[A-Za-z0-9]{20,}`, `AKIA[0-9A-Z]{16}`, `-----BEGIN [A-Z ]*PRIVATE KEY`, `xox[baprs]-`, `password\s*[:=]`, `passwd`, `secret\s*[:=]`, `api[_-]?key`, `token\s*[:=]`, `bearer\s+[A-Za-z0-9._-]{10,}`; e cadeia longa `[A-Fa-f0-9]{32,}` ou `[A-Za-z0-9+/]{40,}={0,2}`;
  - e-mail: `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}`;
  - home de pessoa: `/home/<nome>`, `/Users/<nome>`, `C:\Users`, `/root/`;
  - URL e endereço interno: `https?://`, IPv4, `localhost`, `.internal`, `.local`, `.corp`.
- Comando executável (`curl `, `wget `, `| sh`, `sudo `, `rm -rf`, `chmod `, `eval `, `--no-verify`, `--force`, `git push`, `base64 -d`): 5 linhas, todas descrevendo a trava de `R-VERIFY` que fica (`docs/avaliacoes/auditoria-controles-2611.md:34`, `:65`, `:72`; `docs/avaliacoes/auditoria-controles-2611-conferencia.md:35`, `:38`). Nenhuma é instrução para rodar; não há bloco de código nos dois documentos.
- Nota (não é achado): a "Lista do que só barra" (`docs/avaliacoes/auditoria-controles-2611.md:57` a `:70`) recomenda remover ou juntar controles (`parecer`, ramo "não lê" do `conformidade`, `pesado`, prova local, aviso de contorno do `vigia`, `bateria (pareceres)`, suíte 3.14, lista do `aq`). O documento só recomenda; cada remoção é decisão do dono, uma por uma (`R-DECISAO`, `R-CONFORMIDADE`), e cada uma, quando virar mudança, passa pela catraca com `[afrouxa-regra]` e pede parecer de segurança próprio. O item 2 (texto ilegível passa onde o servidor protege) é o que mais pede essa revisão na hora: o servidor tem de cobrir cada ação crítica que deixar de ser barrada localmente.
- Nota (não é achado): as formas que os hooks não leem (`$x`, `${`, crase, heredoc; `:29`, `:30`) já estão no código público dos hooks no mesmo repositório; o documento não traz forma nova de contorno.
- PA-7 (`docs/engineering/achados-recorrentes.md`) conferido: nenhum item se aplica a documento sem código.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `gh pr diff`, `git diff` e `grep -nEi` com os padrões acima. Lacuna: o varredor de segredos com `--redact` não está no PATH desta estação; o `grep` cobriu os formatos de credencial mais comuns nos três arquivos.
