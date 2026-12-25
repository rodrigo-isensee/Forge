---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-cobre-no-teste
commit: 9298dca1a85f7125e209786573641508f2846eec
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, `COBRE` no módulo de teste, 3.ª rodada (E900.162, PR 1746)

Aprovado, sem achado novo. A4, A2 e A5 da rodada anterior estão corrigidos.

Delta julgado: o commit `9298dca1a` (desde `abbcba502`). O merge `411306254` trouxe a develop `976351fa0`; o que é dela não foi relido (no `bin/forge-testes`, só a linha do mapa de `scripts/anotar-motivo.py`).

## Perguntas do pedido

**1. O A4 está corrigido e a parte 6/10 está verde?** Sim. `CobreNoCorte.rodar` monta o ambiente com `sem_git_herdado`. A parte 6/10 e as outras nove estão verdes no head. Com `GIT_DIR` e `GIT_WORK_TREE` herdados apontando para uma pasta de rascunho, os 5 testes de `CobreNoCorte` passam e nada é criado nela.

**2. A2 e A5 foram atendidos?** Os dois. O `--help` ganhou a forma `COBRE = ("bin/forge-x",)` no `epilog` e os dois cortes no `--afetados`, com teste. As classes de `VARREDURAS` deixaram de ocupar vaga no limite, com teste em 999, 1.000 e 1.001 testes fora a varredura.

**O plano pouco acima do limite é aceitável no envio local?** Sim. As 5 classes de `VARREDURAS` somam hoje 28 testes, então o plano inteiro roda com no máximo 1.028. O desconto vale também para as que a develop já contava: um diff cujo plano na develop passava pouco de 1.000 agora roda inteiro. O efeito é só rodar mais no envio local, nunca tirar módulo, e o CI segue com a suíte inteira.

**3. Quem não declara `COBRE` tem o mesmo plano de antes?** Sim, na amostra. Nenhum módulo do repositório declara `COBRE`. Comparei o `bin/forge-testes` da develop `976351fa0` com o do head, na mesma árvore, em 163 caminhos (metade dos de `bin/`, `hooks/`, `scripts/`, `agents/`, `.github` e `.githooks`, um em cada seis módulos de teste e specs de mutantes): a única diferença é a entrada de `test_testes_tocados.CobreDeclarado`, a conferência do próprio `COBRE`.

**4. Os testes novos falham sem o código?** Sim, os três.

```
vermelho: base=abbcba5029c8 head=c53e9ccce295 módulos=test_mapa_calculado.CobreNoCorte (restrito por --modulos)
test_a_ajuda_mostra_a_forma_do_cobre_e_os_dois_cortes · H=ok · B=falha · prova (asserção)
test_as_varreduras_nao_ocupam_vaga_no_limite · H=ok · B=falha · prova (asserção)
test_o_plano_sem_o_cobre_so_e_montado_se_alguem_declara_o_caminho · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=3
```

Os 2 que passam na base já existiam e só mudaram a montagem do ambiente. A base é o head reprovado, anterior ao merge: a saída lista também arquivos da develop como revertidos, fora do módulo rodado.

## Critério e teste

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O teste novo não herda o git de quem roda (A4) | `test_ambiente_git.LeituraEstatica`; `CobreNoCorte` com `GIT_DIR` herdado | ambiente fora do ponto único | passou |
| O `--help` mostra a forma do `COBRE` e os dois cortes (A2) | `test_a_ajuda_mostra_a_forma_do_cobre_e_os_dois_cortes` | n/a | passou |
| As varreduras não ocupam vaga no limite (A5) | `test_as_varreduras_nao_ocupam_vaga_no_limite` | 999, 1.000 e 1.001 testes | passou |
| Sem declaração, o segundo plano não é montado | `test_o_plano_sem_o_cobre_so_e_montado_se_alguem_declara_o_caminho` | sem `COBRE`, de outro caminho, do caminho, malformado | passou |

## Execução e CI

- ci: 9298dca1a85f7125e209786573641508f2846eec verde

Lido pelos check-runs do sha: 10 partes da suíte, instalação, verificações longas e os 6 jobs de mutação do diff verdes; a `catraca` mais nova verde (a anterior, vermelha, é da rodada antes dela).

Aqui, só o que o diff toca: `test_mapa_calculado`, `test_ambiente_git.LeituraEstatica`, `CobreDeclarado`, `VarredurasNoPlano` e o limite exato de `test_afetados_catraca_custo`: 37 testes, OK.

Mutantes: não os repeti, por ordem; vale a mutação do CI. `bin/forge-mutante --cobertura --base abbcba502` dá como declaradas as três condições mudadas neste delta em `bin/forge-testes`, e a guarda do desconto das varreduras tem mutante em `tests/mutantes/v052-mapa-cobre-no-teste-4.json`.

## Afrouxamento

afrouxamento real: não. Comparado com a develop, nenhuma regra, teste ou guarda sai. O limite de 1.000 segue igual para os módulos; o desconto das varreduras só mantém no plano local o que antes sairia, e a suíte inteira segue no CI do PR.

Não cumprido, por ordem: `forge-check pr --previo`.
