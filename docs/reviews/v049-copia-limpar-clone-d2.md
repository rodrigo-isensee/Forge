---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-clone-d2
commit: 7338650994fa4cd3262521202d9de0917ee3d241
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049, forge-copia limpar com o pycache gerado (PR #1210, E1.378)

Li o diff `2191ba45..73386509` (1 commit, 5 arquivos): `bin/forge-copia` (+15 −2), os dois testes novos de `tests/test_forge_copia.py`, a spec nova `tests/mutantes/v049-copia-limpar-clone-d2.json` (M1 a M6), o M12 realinhado da `v049-copia-caminho-real-2.json` e o fragmento em `changelog.d/`.

- ci: 7338650994fa4cd3262521202d9de0917ee3d241 verde

Run CI 47490908455 e Catraca 47490908550 no head `73386509`, todos os jobs em success: as 10 partes da suíte, `instalação (python 3.14)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `teto de pulados`, `catraca` e `catraca (conferência)`. Os skipped são os jobs de push na develop. O run do `1249375c` (parecer de segurança, só docs) ainda roda e não muda o código revisado.

## O que foi conferido
1. **Faz o que o cartão pede (E1.374), nem mais nem menos.** O status da limpeza passa a `--porcelain -z --ignored -uall`, e `gerado` tira da conta só a entrada `!! .../__pycache__/<nome>.pyc`. O bytecode não ignorado (`??`), o `.pyc` fora do `__pycache__` ou na raiz e outro arquivo ignorado dentro do `__pycache__` seguem segurando a cópia. Vale para o clone D2 e para a cópia de item, como o PR declara.
2. **O `-z` é a escolha certa.** Sem ele, o git cita o caminho com espaço ou acento entre aspas, e o `split("/")` erraria o nome. Com o `-z`, a segunda parte de um rename sai sem o prefixo `XY ` e fica na conta, o que falha fechado. O `split("\0")` com `if e` descarta o separador final.
3. **Testes de comportamento** (checklist 7 e 12). `test_clone_com_pycache_gerado_e_apagado` cobre os dois caminhos, detach e branch, com o pycache em `bin/` e na raiz; antes da correção ele dá rc 2. `test_o_que_nao_e_bytecode_ignorado_no_pycache_fica` cobre o ramo de falha de cada guarda. O caso "notas no pycache" põe também um `.pyc` válido ao lado, e isso prova que o filtro não esvazia a lista inteira. Suíte do item à mão: `python3 -m unittest tests.test_forge_copia.Limpar`, 41 testes OK.
4. **Guardas e mutantes.** Há um mutante por linha de guarda: as três de `gerado`, o `if cmd[0] == "status"`, o filtro da compreensão e o `-uall`, cada um com um teste que o mata. O M12 antigo segue a linha mudada (AR-12). Não rodei mutantes nesta máquina (ordem desta noite); eles rodam no CI, que está verde.
5. **Tamanho (H1).** São 15 linhas de código em `bin/forge-copia`, docstrings incluídas, para um comportamento só.
6. **Regras.** `R-CUSTO`: nada pago, só git local. `R-NEUTRO`: nada de projeto. O fragmento de `changelog.d/` está presente e o `CHANGELOG.md` ficou intocado. O commit segue os Conventional Commits em português, e o único item do Entregar do autor (código, testes, specs, fragmento) está nele.
7. **Risco aceito no PR.** O filtro é por nome, e um arquivo de trabalho ignorado chamado `__pycache__/x.pyc` sairia com a pasta. O PR declara o risco, e quem julga o ataque é o parecer de segurança; não é achado meu.

## Achados
- A1 (recomendado) bin/forge-copia:313 · Com -z o git não cita mais o caminho, e o ler (text=True, só OSError) quebra com UnicodeDecodeError num nome não UTF-8: o limpar sai com traceback e rc 1 em vez da recusa rc 2. Falha fechada (a cópia fica); vira cartão: ler em bytes ou errors=surrogateescape.

## Parecer
**Aprovado** no head `7338650994fa4cd3262521202d9de0917ee3d241`. A correção é mínima e tira da conta de sujeira só o bytecode gerado e ignorado, com o resto do ignorado segurando a cópia como antes. Os testes são de comportamento, as guardas têm mutante declarado e o CI do head está verde. O A1 é recomendado: falha fechada num caso raro (nome de arquivo não UTF-8, sonda em repositório local: `UnicodeDecodeError` no `sujeira`, onde antes saía `?? "a\377.txt"` citado). Vira cartão depois do merge e não bloqueia.
