---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-afetados-sem-aviso
commit: acba0432828bccf0faf6117d2bf19c56b78f1661
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (PR 1257, PREPUSH-AFETADOS-NO-OP-SEM-AVISO, E1.570)

- ci: acba0432828bccf0faf6117d2bf19c56b78f1661 verde

Os commits seguintes ao `commit:` (`c5a20f95`, `9e268c1f`) só acrescentam `docs/reviews/` e `docs/security/`; o código testado é o de `acba0432`. Mutantes: nenhum rodado aqui (a mutação é do CI, ordem do brief); a spec `tests/mutantes/v049-afetados-sem-aviso.json` declara 1 mutante, que cobre a única condição Python nova (`if not caminhos` em `motivo_sem_teste`).

## Achados

## Critério → teste → resultado
O pedido não traz `CA-n` numerado; a obrigação é o cartão PREPUSH-AFETADOS-NO-OP-SEM-AVISO: o "nada a rodar" do `--afetados` diz que nenhum teste rodou e por quê, sem mudar o prefixo que o hook casa nem o código de saída.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Diff vazio (HEAD na base) diz "nenhum teste rodou" e "nenhum arquivo mudou desde o ancestral comum com develop" | `ExecucaoAfetados.test_afetados_com_head_na_base_diz_que_nao_rodou_e_por_que` (com e sem `--listar`) | diff vazio; prefixo `forge-testes: nada a rodar` (contrato do pre-push); sem `testes.log` | passou; na base cai (asserção) |
| Arquivo mudado que nenhum teste lê diz a contagem e "nenhum teste os lê" | `ExecucaoAfetados.test_afetados_sem_teste_mapeado_diz_que_nao_rodou_e_por_que` (diff e `-- caminho`) | 1 arquivo sem mapa; não vaza o texto de diff vazio | passou; na base cai (asserção) |
| Código de saída 0 e demais ramos do `--afetados` intactos | testes herdados de `Execucao`/`ExecucaoAfetados` no mesmo módulo | `n/a` | passou (216 sem mudança de veredito) |

## Cenários e resultado real

Vermelho antes do verde (`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho d2dd4dd2aa753376e541534133faf54992af75fc --modulos test_testes_tocados`, saída 0):
```
vermelho: base=d2dd4dd2aa75 head=acba0432828b módulos=test_testes_tocados (restrito por --modulos)
tests.test_testes_tocados.ExecucaoAfetados.test_afetados_com_head_na_base_diz_que_nao_rodou_e_por_que · H=ok · B=falha · prova (asserção)
tests.test_testes_tocados.ExecucaoAfetados.test_afetados_sem_teste_mapeado_diz_que_nao_rodou_e_por_que · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=216; prova (asserção)=2; pulado=1
```
Nenhum teste cai no HEAD; o pulado é herdado e não é dos testes novos.

Bordas sondadas à mão (`--afetados`, sem rodar teste de fato):
- Diff vazio com `--base origin/melhoria/v049-afetados-sem-aviso`: 1.ª linha `forge-testes: nada a rodar (nenhum teste afetado): nenhum teste rodou; nenhum arquivo mudou desde o ancestral comum com origin/melhoria/... (HEAD na base ou envio sem diff). O CI do PR roda a suíte inteira.` Saída 0.
- Base inválida (`--base nao-existe`): `forge-testes: não consegui ler o git (...)`, e não o "nada a rodar": o erro de leitura não se confunde com diff vazio.
- Arquivos de docs dados após `--`: cai no plano com corte por limite, não no ramo novo (comportamento anterior, inalterado).

Cobertura das linhas mudadas: as duas ramas de `motivo_sem_teste` (`not caminhos` e o caso com arquivos) e a linha impressa do "nada a rodar" são exercidas pelos dois testes novos; nenhuma linha mudada ficou sem teste. O ramo `else` ("nada alterado; nada a rodar.", sem `--afetados`) não foi tocado.

CI: head revisado `acba0432` com os checks Catraca, Obsoletas e CI concluídos em sucesso (`gh run list --commit acba0432...`); no head atual da branch (`9e268c1f`, só docs) a `bateria (suíte verde, falta parecer)` está verde e `bateria (espera parecer)` pendente, como esperado enquanto faltam os pareceres.
