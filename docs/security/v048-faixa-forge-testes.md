---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-forge-testes
commit: 7b2b563bcda696855d6f79e1c12d3af963a07fee
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 E14.370 (AFETADOS-LOCAIS, E14.341), 1ª rodada no 7b2b563b

## Gatilhos
Gatilhos: controle do Forge (bin/forge-testes, plano de testes consumido pelo forge-mutante e pelo conferir-reversao), troca de regra protegida por teste (opção C da M8, rótulo do dono na catraca)

- ci: 7b2b563bcda696855d6f79e1c12d3af963a07fee vermelho (run 46259557548: `suíte (python 3.12, parte 5/5)` failure em `test_afetados_catraca_custo.LimiteLocal.test_testes_do_arquivo_mudado`; partes 1-3 ainda pendentes na leitura; bateria, instalação, catraca e parte 4/5 verdes)

## Achados
- A1 (bloqueante) tests/test_afetados_catraca_custo.py:121 · CI vermelho no head: o tests/test_forge_testes.py novo do diff entra pela convenção em testes_do_arquivo(["bin/forge-testes"]), que dá {test_testes_tocados, test_forge_testes}; a asserção espera só test_testes_tocados. Reproduzido local (S1).
- A2 (recomendado) bin/forge-testes:435 · modulos_do_teste cobre importação, caminho literal e glob, mas não o módulo carregado pelo nome: tests/test_fechar_tmp.py:13-25 roda test_fechar_pr_numero por `python -m unittest <nome>`; o plano de tests/test_fechar_pr_numero.py sai só com ele (S2).

## Sondas
- S1 · cd tests && python3 -m unittest test_afetados_catraca_custo.LimiteLocal.test_testes_do_arquivo_mudado · espera: OK · obtido: FAILED, "Items in the first set but not the second: 'test_forge_testes'" (igual ao log do CI)

## Detalhe dos achados
Diff lido inteiro (`git diff 31ddb406..7b2b563b`, 8 arquivos). A mudança troca a opção C da M8 (todo módulo de teste no diff dava a suíte completa) pelo plano dirigido `modulos_do_teste` (`bin/forge-testes:426-436`): o módulo, o fecho de importação (`fecho_de_importacao`, extraído de `quem_importa` sem mudar o comportamento dele), `JUNTO_DO_MODULO`, quem cita o caminho literal e quem varre `tests/` (`VARRE_A_PASTA_DE_TESTES`, `bin/forge-testes:318`, inclui `rglob`).

- **O que não afrouxa (conferido):** o portão continua sendo o CI do PR com a suíte inteira (`.github/workflows/ci.yml:132`, `scripts/suite-partes.py`, sem mudança). O envio local usa `planejar_afetados` (`.githooks/pre-push:587`), que este diff não toca, e o `forge-check pronto` usa o `--afetados` (`bin/forge_pronto.py:6`). O `forge-mutante` usa o `--listar` só para limitar os testes que matam mutantes (`bin/forge-mutante:1195`); plano menor deixa mais mutantes vivos, o que reprova, não aprova. Mudança em hook, catraca ou forge-check continua no plano deles pelo MAPA, e `bin/forge-testes` e `tests/config.json` seguem em `ALTERA_O_MAPA` (suíte completa). Falha fechada mantida: módulo apagado, link, ilegível ou fora de pacote não entra em `textos_dos_testes` (`bin/forge-testes:506-519`) e `modulos_do_teste` devolve None, o que dá a suíte completa (testado em `tests/test_testes_tocados.py:166-167`). A troca da opção C passa pela catraca (`catraca (espera rótulo)`), que exige o rótulo do dono: não registro achado de regra.
- **A1:** defeito provado pelo CI do head, fora da intenção do PR mas causado por ele (o arquivo novo `tests/test_forge_testes.py` casa com a convenção `bin/forge-x -> tests/test_forge_x.py`). Severidade: baixa para a segurança, bloqueante pelo CI vermelho. Correção mínima: a asserção de `tests/test_afetados_catraca_custo.py:121` passa a esperar `{"test_testes_tocados", "test_forge_testes"}` (e o comentário cita a convenção); conferir as partes 1-3 quando terminarem. Esforço P. Dono: o autor do PR (developer).
- **A2:** varri a família inteira contra o corpus de `tests/`: para cada módulo de teste com plano dirigido, procurei outro módulo que cite o nome dele fora do plano (50 pares). Quase todos são comentário ou texto de fixture; o caso real é `tests/test_fechar_tmp.py:13-25`, que executa `test_fechar_pr_numero.PrPorNumero...` em subprocesso. O comentário removido (`bin/forge-testes:283` na base) citava exatamente "carregá-los pelo nome" como razão da opção C. Caminho: uma mudança em `test_fechar_pr_numero` que volte a deixar lixo em `$TMPDIR` passa no plano local e só o CI a pega. Sem caminho de ataque (o CI é o portão); recomendação de completude. Correção mínima: em `modulos_do_teste`, somar `citam(textos, {f"{nome}.", f"\"{nome}\"", f"'{nome}'"})` (nome pontuado ou entre aspas), com um caso no `MapaCobreImportacaoEVarredura` para o par `test_fechar_pr_numero` -> `test_fechar_tmp`. Esforço P. Dono: o autor do PR.
- **S2 (sonda de A2):** `python3 -I bin/forge-testes --listar -- tests/test_fechar_pr_numero.py` deu `forge-testes: dirigido (test_fechar_pr_numero)`, sem `test_fechar_tmp`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei git, a biblioteca padrão (sonda de varredura do plano por módulo) e o `gh`, só para ler checks e o log do job. O diff não traz segredo nem credencial; o detector de segredos não foi rodado. Linter e auditor de workflows não se aplicam (nenhum workflow no diff).
