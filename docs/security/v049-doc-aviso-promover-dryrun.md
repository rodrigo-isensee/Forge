---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-doc-aviso-promover-dryrun
commit: 5c41df41c6bb17102365cc5ff7d0d8740834af4f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1466, aviso de controle do --promover --dry-run no guia, E1.2057)

- ci: 5c41df41c6bb17102365cc5ff7d0d8740834af4f verde

## Gatilhos
Gatilhos: controle do Forge (texto do guia sobre a catraca, `tests/catraca.py`, e o rótulo do dono, R-CONFORMIDADE; nenhum arquivo de controle mudado).

## Escopo lido
1.ª rodada. Diff `c61cbc5a..5c41df41` (2 commits): `docs/fechamento-integrador.md:108` (uma frase no item "Promoção pela marca"), `tests/test_docs_metodo_merge.py:38` (um teste), o arquivo de mutantes `tests/mutantes/v049-doc-aviso-promover-dryrun.json` e o fragmento `changelog.d/v049-doc-aviso-promover-dryrun.md`. `bin/`, `scripts/` e `tests/catraca.py` sem mudança (`git diff --quiet` no intervalo). Relidos `avisar_controle` (bin/forge-fechar:2146-2164), o ramo `--promover --dry-run` (bin/forge-fechar:2177-2201), `base_efetiva` (tests/catraca.py:196) e a exceção do rótulo já posto (tests/catraca.py:8-13 e 1723).

## Conclusão
A frase descreve o que o script já faz e não ensina a contornar a catraca.
- Fidelidade: o aviso sai no fim do ramo `--promover --dry-run`, depois dos passos impressos e antes do `exit 0` (bin/forge-fechar:2199-2200): "no fim" e "não muda o código de saída" batem. O diff vai do `git merge-base` com a `origin/homolog` local ao sha (tests/catraca.py:196-198), a lista é a `PROTEGIDOS` da catraca carregada conferida (bin/forge-fechar:2150-2158), e a mensagem e a ressalva do rótulo de mesmo blob batem com a doc.
- Contorno: o texto diz que o rótulo é do dono e será pedido; não traz comando de rótulo, não sugere que um agente o aplique, não diz que o aviso dispensa a catraca do PR nem que a ausência dele libera. A exceção citada (rótulo já posto pelo dono no PR mesclado que mudou o arquivo, de mesmo blob) é a regra que a própria catraca aplica e documenta (tests/catraca.py:11-13); não cria caminho novo, e cumpri-la exige ato do dono.
- Falso negativo do aviso: com a `origin/homolog` local velha, o aviso pode faltar; a doc diz "local", e o portão real segue sendo a catraca no PR de promoção, que mede no servidor. Sem ganho para quem quer passar mudança de controle sem o dono.
- Teste e mutante: o teste novo passa aqui (`tests.test_docs_metodo_merge`, 4 testes OK); a guarda do arquivo de mutantes remove a frase e o teste afirma literalmente "toca caminho de controle que a catraca protege", então morre. O `forge-mutante` recusou pela carga da máquina, sem executar. A fragilidade do teste (só confere o nome da função no script) já é o A1 do review e não é de segurança.

## Detalhe dos achados
Sem achado de segurança. Os recomendados do review (A1 e A2) e do QA (A1) são de exatidão do texto e do teste, sem caminho de ataque; não os repito.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff e do script; o scanner de segredos não está no PATH (lacuna registrada; o diff não tem forma de chave, lido à mão). Suíte inteira pelo CI do head (runs CI, Catraca e Obsoletas em `success` no 5c41df41).
