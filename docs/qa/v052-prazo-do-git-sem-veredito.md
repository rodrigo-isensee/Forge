---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-prazo-do-git-sem-veredito
commit: efa946e419b063b543ef4eb4d144cd0fe6483e2e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: prazo do git sem veredito (E900.394, PR 1788)

Aprovado. Reavaliação do delta `dc15652d..efa946e4` (E900.372 e E900.396), só testes. O A1 do parecer anterior está fechado. O que aquele parecer aprovou no código de produção segue valendo, porque `bin/` não mudou.

- ci: efa946e419b063b543ef4eb4d144cd0fe6483e2e verde

## Achados
- A2 (recomendado) bin/forge-testes:1764 · Prazo do git estourado no `rev-parse --show-toplevel` sai 1, também com `--vermelho` (o `forge-mutante` sai 2 no mesmo caso). Já era assim na base e fica fora de "resolver a referência"; segue aberto e vira cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: o módulo novo está na lista esperada do mapa | `test_forge_mutante_tem_regra_no_mapa_e_nao_cai_na_suite_completa` | lista exata | passou |
| A ferramenta sob teste vem do texto do arquivo, nunca de compilado velho | `Carga.test_compilado_velho_de_mesmo_tamanho_e_mtime_nao_vale` | mesmo tamanho e mesmo mtime | passou; falha com o carregamento anterior |
| O mutante que variava entre rodadas morre | sonda descrita abaixo | mutante gravado no mesmo segundo | passou |
| Nenhuma asserção saiu | leitura do diff do delta | n/a | passou |
| Prazo na base e no head sai 2 com o motivo, o resto como antes | os oito testes anteriores do módulo | base e head | passou |

## Resultado real do delta
`python3 -m unittest -v tests.test_prazo_do_git_sem_veredito`: `Ran 9 tests`, `OK`.

`python3 -m unittest tests.test_testes_tocados.MapaCobreOQueOsTestesLeem`: `Ran 6 tests`, `OK`.

O delta não remove linha de asserção: troca o carregamento da ferramenta, acrescenta `-B`, a classe `Carga` e um nome na lista esperada.

### Causa do mutante instável
O CI do head `44e845d1` deu o mutante da saída no head do `forge-mutante` como vivo (check-run 160379542856); em `dc15652d` e em `efa946e4` a mutação passou. A sonda roda numa cópia descartável de `bin/` e `tests/`, grava o mutante com o mesmo tamanho e força o mesmo mtime, o que torna determinística a coincidência que na rodada dependia do relógio:

```
motorista do head | teste de carga: passa
motorista do head | controle do teste no head: passa
motorista do head | sob o mutante de mesmo tamanho e segundo: falha
motorista anterior | teste de carga: falha
motorista anterior | controle do teste no head: passa
motorista anterior | sob o mutante de mesmo tamanho e segundo: passa
```

Com o carregamento anterior, o compilado do controle serve ao mutante e ele sobrevive; com o do head, ele morre. A causa está provada, e o teste `Carga` a guarda.

Vermelho antes do verde do teste `Carga`: a linha "motorista anterior | teste de carga: falha" acima. O `forge-testes --vermelho` não serve aqui, porque reverte só arquivos fora dos testes e a correção é no próprio teste.

### Mutação
A rodada vale a do CI no head: check-run `mutação (specs do diff)` 160394562322, `success`. À mão, o `bin/forge-mutante` recusou três vezes sem executar ("CPU estrangulada no cgroup"), então não há saída local colada. O delta não muda linha de guarda nem a spec.

## CI do head de código
Check-runs de `efa946e4`: as dez partes da suíte, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, instalação, mutação, teto de pulados, `catraca` e `catraca (conferência)` com `success`. O agregado `bateria` aparece como "suíte verde, falta parecer".

## Afrouxamento
Afrouxamento real: não. Comparado com a develop, o diff não remove teste nem asserção e não muda config ou regra; a lista esperada do mapa ganha o módulo novo e continua exata; o prazo estourado passa de 1 para 2, e os dois códigos seguem diferentes de zero.
