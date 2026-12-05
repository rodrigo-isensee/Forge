---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r2-remoto-https
commit: a794148fbf55c438035c2649071e787a8d99d0e3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.314, PR 1202, corte R2 do G2)

Instância diferente da autora (entrega E1.308). Review em paralelo com QA e segurança no mesmo head.

## Escopo lido
- Diff `ba53eebf..a794148f`, um commit (Conventional Commits em português): `bin/forge_pareceres.py:18` (`REMOTO`: `https?` vira `https`), dois casos novos em `tests/test_forge_pareceres.py:302-303`, spec nova `tests/mutantes/v049-g2-r2-remoto-https.json` (M1), fragmento `changelog.d/v049-g2-r2-remoto-https.md`. Uma linha de código, bem dentro do teto H1.
- Contexto: seção 4 de `docs/arquitetura/v049-g2-estado.md` (corte R2, M18.1 A1). O diff faz o que a tabela pede: um comportamento, mesmo arquivo e linha, a mensagem de recusa que já existia.
- O `REMOTO` é usado só por `fullmatch` (`bin/forge_pareceres.py:132`), então `http://...` não escapa pela outra alternativa (`[^@/:]+@`): ela não aceita `:` nem `/` antes do `@`, e o caso `http://x-access-token:abc@github.com/...` do teste confirma isso.

## Checklist
1. Pedido: `http://` recusado no `publicar` e na leitura (ambos passam por `repositorio_do_remoto`); `https://` e ssh seguem aceitos (`test_formas_do_remoto_que_valem`, `tests/test_forge_pareceres.py:308-310`, intocado e verde). Nem mais, nem menos.
2. Regras: aperta, não afrouxa; `bin/forge_pareceres.py` está em `PROTEGIDOS`, então vale o `afrouxa: não` do parecer de segurança ou o rótulo do dono (`R-CONFORMIDADE`). Versão e `CHANGELOG.md` intocados; fragmento em `changelog.d/`. `R-NEUTRO` ok.
3. Legível: o comentário da linha cita a origem (`M18.1 (A1: sem http://)`).
7. Testes: os dois casos novos (com e sem credencial na URL) recusam com a mensagem existente. O mutante M1 é exatamente a linha da base (`https?`), então ele morrer prova que o teste falha antes do conserto.
9. Commit limpo; guarda com um mutante declarado, teste de comportamento do ramo de falha (subprocesso com `git remote`, não leitura da fonte).
10. Critério de reversão no documento de arquitetura (seção 4: `origin` legítimo em `http://` interno volta só com risco aceito pelo dono).

## Verificações
- ci: a794148fbf55c438035c2649071e787a8d99d0e3 verde

`gh pr checks 1202` no head `a794148f` (run 47466076146): todos `pass` (instalação, suíte 1 a 10, verificações longas, passos, teto de pulados, árvore provada, catraca (conferência)), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. Não rerrodei o SHA.
- Testes afetados: `python3 -m unittest tests.test_forge_pareceres.RemotoDoPr` · 5 testes, OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v049-g2-r2-remoto-https.json` · `M1 · morreu · bin/forge_pareceres.py:18`.
- `bin/forge-mutante --cobertura --base ba53eebf` · rc 0, sem linha não coberta.

## Parecer
Aprovado. Uma linha, um comportamento, teste que falha antes (provado pelo M1 igual à base) e CI verde no Revisar-sha.
