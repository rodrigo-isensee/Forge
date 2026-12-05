---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-clone-d2
commit: 7338650994fa4cd3262521202d9de0917ee3d241
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 copia-limpar-clone-d2 (PR 1210, E1.379)

Escopo: o diff da entrega (`bin/forge-copia`, `tests/test_forge_copia.py`, spec de mutantes). Regra: COPIA-LIMPAR-PYCACHE (o `__pycache__/*.pyc` ignorado e gerado não segura o limpar da cópia; outro ignorado, mesmo no `__pycache__`, segura).

- ci: 7338650994fa4cd3262521202d9de0917ee3d241 verde
Check-runs do commit 73386509: suíte 1 a 10 de 10, instalação, catraca, verificações longas e passos todos success; `bateria (espera parecer)` do head de parecer espera só este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Clone D2 e cópia de item com `__pycache__/*.pyc` ignorado são apagados | `Limpar.test_clone_com_pycache_gerado_e_apagado` (subtestes `detach` e `branch`) | pycache na raiz e em subpasta | passou; cai na base |
| `.env`/arquivo ignorado fora do pycache segura | `Limpar` existente (`.env.local` ignorado) | ignorado comum | passou |
| Arquivo que não é `.pyc` dentro de `__pycache__` segura | `test_o_que_nao_e_bytecode_ignorado_no_pycache_fica`, caso "notas no pycache" | extensão | passou |
| `.pyc` fora de `__pycache__` segura (subpasta e raiz) | mesmo teste, casos "pyc fora do pycache" e "pyc na raiz" | diretório pai | passou |
| Bytecode não ignorado segura (motivo "mudança ou arquivo novo") | mesmo teste, caso "pycache não ignorado" | prefixo `!!` | passou |

## Vermelho antes do verde
Comando: `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 2191ba4555c2a12515f2f0c4c501a31371969c76 --modulos test_forge_copia` · rc=0
```
vermelho: base=2191ba4555c2 head=0e8d7e25a732 módulos=test_forge_copia (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-limpar-clone-d2.md, docs/reviews/v049-copia-limpar-clone-d2.md, docs/security/v049-copia-limpar-clone-d2.md
tests.test_forge_copia.Limpar.test_clone_com_pycache_gerado_e_apagado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=123; prova (asserção)=1
```
O teste das bordas passa na base por construção (guarda contra afrouxar demais; ele só pode cair sob mutante), por isso "não prova" ali é esperado.

## Mutantes
Nenhum mutante rodou nesta máquina (ordem da noite). A spec `tests/mutantes/v049-copia-limpar-clone-d2.json` declara M1 a M6. `bin/forge-mutante --cobertura --base 2191ba45` lista as quatro condições mudadas (`bin/forge-copia:301`, `:304`, `:320`, `:321`) como cobertas por M1, M2, M4 e M5; M3 e M6 cobrem o `return` e o `-uall`. O CI do PR não tem passo de mutante (só o `diario.yml` chama o `forge-mutante`), então o resultado real fica sem prova de execução aqui. Leitura manual: M1 deixa passar o `??` do caso "pycache não ignorado"; M2 o `.pyc` fora do pycache; M3 o `notas.txt`; M4, M5 e M6 deixam o `.pyc` segurar o clone do primeiro teste. Cada um cai no teste declarado.

## Cenários e resultado real
Bordas lidas no código: o `-z` com `-uall` lista cada ignorado por arquivo (o pycache inteiro sai da conta só se todo arquivo é `.pyc`); caminho sem `/` não vira bytecode gerado. Sem defeito encontrado.
