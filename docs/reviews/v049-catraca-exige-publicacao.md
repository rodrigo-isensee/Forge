---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-exige-publicacao
commit: a685bd4b4c73dd76709bdcc2ac7670c816cad18c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (CATRACA-APROVADO-FORJADO, PR-4, PR 1432)

Etapa E1.1777, brief v049-tech-lead-949, head a685bd4b, base 8e4a6898 (merge-base com a `develop`). Esta é a primeira rodada. O autor fez a etapa E1.1753 e o QA escreveu os testes antes, na E1.1747. Conferi pelo `gh pr view 1432 --json headRefOid` que o head do PR é o próprio a685bd4b, então não há commit depois dele.

- ci: a685bd4b4c73dd76709bdcc2ac7670c816cad18c verde

## Parecer
Aprovado. O `tests/catraca.py` ganha a opção `--publicacoes`. No modo pareceres, `_pareceres_e_espera` confere a publicação da dona (a conta do `BASE_REPO`) para o último parecer de cada tipo que aprova, pela `conferir_publicacao` do PR-1:
- `vale` segue.
- `falta` é espera (rc 3).
- `diverge`, a leitura que falha e o PR fora da forma são defeito (rc 1, `R-REVIEW`).
- Sem a opção e com um parecer que aprova, o resultado é rc 1.

O defeito prevalece sobre toda espera. A leitura dos arquivos fica em `_pareceres_do_arquivo` sem mudar de lógica: só passa a acumular a lista `aprovam`. A biblioteca chamada sem `conferencia` se comporta como antes. O item faz o que o brief pede, nem mais nem menos. São 51 linhas líquidas em `tests/catraca.py` (61 entram e 10 saem) num comportamento só, dentro do H1.

- CI: o run `CI` 49086232979 e o run `Catraca (conferência)` 49086242099 do head estão concluídos e verdes, e2e e as 10 partes da suíte incluídos. O check `catraca` em vermelho (run 49086232953) e os dois pendentes esperam o rótulo do dono ou este parecer, e o G3 os deixa de fora.
- Ligação com o CI: o passo `pareceres` do `.github/workflows/ci.yml` (linhas 736 a 741) já passa `--publicacoes` quando o script da base declara a opção. O passo "Publicações do PR" derruba o job antes de faltar o JSON. O `PR_NUMBER` e o `BASE_REPO` já estão no env. Por isso o rc 1 sem a opção não acontece no CI, e a decisão está registrada no PR com o teste `test_sem_a_opcao_com_parecer_que_aprova_reprova`.
- Forma do JSON: raiz que não é objeto, `statuses` que não é mapa e campo ausente chegam à `conferir_publicacao` como `TypeError`, `AttributeError` ou `KeyError`. Ela os converte em `ValueError`, e `publicacao_dos_aprovados` transforma isso em defeito. Não sobra exceção solta. Os casos A8 de `LeituraFalha` cobrem isso de ponta a ponta.
- Testes: rodei `python3 -m unittest tests.test_catraca_autoria` no head: 54 testes OK, sem `expectedFailure`. As 3 mudanças do autor nos testes do QA estão explicadas no PR: o instante do A3, o `test_a7_status_failure_com_o_mesmo_texto_reprova` novo e os ids M20 a M28. O mérito delas cabe ao parecer do QA. Do lado do código, nenhuma das três afrouxa o veredito: o A3 segue barrando, por espera, e o A7 novo fecha o M24 de ponta a ponta.
- Mutantes: `bin/forge-mutante --processos 1` com as specs `v049-e1819-4`, `-5` e `-6` deu 19 de 19 mortos (M20 a M38), rc 0. Na primeira tentativa ele recusou por carga e eu esperei. `--cobertura --base 8e4a6898` não acusa linha descoberta: cada guarda nova (linhas 2446, 2549, 2551, 2564, 2569, 2573, 2584 e 2587) tem o seu mutante. `--conferir` deu "o trecho de cada spec do diff está no lugar".
- Regras de leitura do `praticas.md` que alcançam o diff (nomes, tamanho das funções, duplicação, regras com ID): nada a apontar. O PR traz critério de reversão mensurável e o fragmento `changelog.d/v049-catraca-exige-publicacao.md`. Os commits estão limpos, em Conventional Commits em português. A segurança e o QA dão os pareceres deles na mesma branch, e este parecer não os refaz.
- Junção: pela decisão técnica do Jarvis, o PR só entra depois que a 0.49.8 estiver na `main` e na cópia vigente. Este parecer não muda isso.
