---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: 59165572f0365d159bf45a59e14bed4057021f63
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 E1.3053, PR 1615 (COPIA-APAGA-AO-ENVIAR, volta 3 por delta)

Delta lido (`forge-check parecer delta`): `b7217afc..59165572`. No domínio está só `bin/forge-copia`. O `sujeira` ganha o parâmetro `sombra` (`:594`), e o status leva `--ignore-submodules=all` com `sombra or rede` (`:599`). O `conferida` passa `sombra=True` (`:1096`). Fora do domínio ficam `tests/test_forge_copia_varrer.py` (teste novo da S5) e as specs de mutante (M59 nova, `de` da M42 realinhado). A rodada anterior está no git (`699018ce`). Revisão feita na cópia própria (`forge-copia --papel security-engineer`).

## Gatilhos
Gatilhos: remoção de pasta, git sobre a cópia que o agente escreve, processo fora do sandbox (o modo roda pelo atalho), afrouxamento de trava.

**Afrouxamento real além do declarado: não.** O delta só aperta: o status da sombra deixa de descer ao submódulo também com `rede=None` (o `avaliar` do `--entregues`). Os outros chamadores do `sujeira` (`:673`, `:691`, o `limpar` fora do `--entregues`) seguem com `sombra=False`, iguais à volta anterior. Todos os chamadores do `conferida` (`:662`, `:1172`, `:1190`) passam pela flag. O afrouxamento declarado (sem PR aberto e sem uso de 60 min, ordem do dono 18/12 14:00) segue o único.

## Achados

## Sondas

## Detalhe dos achados
**Estado dos achados anteriores.**
- A1, A4, A5: resolvidos (volta 1), e o delta não os toca.
- A2 e A3: como na volta 1 (cartões ao `software-architect`).
- A6: resolvido. A sonda S5 da volta 2, repetida sem mudança no head `59165572`, deu MARCA ausente (gancho disparado logo após o `ls-files --stage`). No binário de `b7217afc`, a mesma sonda deu `MARCA: comum=nenhum`, como na volta 2. O gitlink posto na janela continua a segurar a cópia: o `ls-files` do `conferida` do `remover` o vê antes do rename, e o teste do autor confere que a pasta fica.

**Vermelho provado.** `test_gitlink_entre_ls_files_e_status_nao_roda_o_filtro` passa no head e falha com a flag de volta a `if rede` (mutação feita à mão na cópia e desfeita); é a M59 da spec `v049-copia-apaga-ao-enviar-8.json`. A classe `Entregues` e o `Apagar.test_s2_submodulo_depois_da_leitura_do_indice` (33 testes) passaram na cópia própria.

**Suíte:** CI do head `59165572` (run 50693166300): as dez partes da suíte, a instalação e a mutação das specs do diff estão verdes. Só `bateria (pareceres)` e `bateria` estão vermelhos, porque os pareceres deste head ainda não estavam gravados.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, leitura do diff, a sonda S5 (herda a classe `Entregues` num diretório temporário, sem rede) no head e em `b7217afc`, a classe `Entregues` e a mutação à mão. Faltam no ambiente gitleaks, semgrep, osv-scanner, zizmor e actionlint (lacuna; o delta não traz segredo, workflow nem dependência).
