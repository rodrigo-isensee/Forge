---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-arquiteto-desenho-duravel
commit: 746dee2e98c71fb9f6bfbc1ca60a6f79c80190b7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 arquiteto-desenho-duravel (PR 1468, E1.2073)

- ci: 746dee2e98c71fb9f6bfbc1ca60a6f79c80190b7 verde

Escopo testado: o diff da entrega sobre a base 28135203 (4 arquivos): `agents/software-architect.md` (passo 3), o teste novo em `tests/test_forge.py` (classe `TextosAQ3Arquiteto`), a spec de mutante e o fragmento de changelog. O head remoto 6c638b59 só soma `docs/reviews/v049-arquiteto-desenho-duravel.md` (confirmado por `git diff 746dee2e 6c638b59 --stat`: 1 arquivo, 39 linhas), fora do domínio do QA.

## Critério → teste → resultado
| Critério (pedido E1.2058 e E1.2073) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O passo 3 manda gravar em pasta durável o desenho, ataque ou parecer prévio que um cartão vai citar, antes de a etapa fechar | `TextosAQ3Arquiteto.test_desenho_citado_por_cartao_vai_para_pasta_duravel_no_passo_3_ou_4` | uma única linha com "scratchpad" entre o passo 3 e o próximo `##`; os 4 trechos na mesma linha | passou |
| O corte não perde instrução: os 3 caminhos tirados do passo 3 seguem em lugar que o agente carrega | leitura de `skills/software-architecture/SKILL.md` (agente declara `skills: software-architecture`) | caminhos de visão geral, modelo de dados e ADR | passou (ver "Julgamento do corte") |
| Texto do agente continua único (sem duplicar texto de regra) | `python3 -m unittest tests.test_forge.AntiDuplicacao` (sem `-I`) | texto de regra copiado | passou (rc=0) |
| Testes irmãos da classe (T de AQ3 do arquiteto) seguem verdes | `python3 -m unittest tests.test_forge.TextosAQ3Arquiteto tests.test_forge.AntiDuplicacao` | frases de afrouxamento e de ADR | passou (5 testes, OK) |
| Suíte inteira no head | check-run `bateria` e as 10 partes da suíte do CI | n/a | passou (CI do head, linha `ci:` acima) |

## Julgamento do corte (o texto perde instrução?)
Não perde. Saíram do passo 3 só os três caminhos `docs/architecture/overview.md`, `docs/architecture/data-model.md` e `docs/architecture/adr/NNNN-<titulo>.md`; todos continuam nos títulos da skill `software-architecture` (linhas 12, 22 e 37 do `SKILL.md`), que o agente carrega pelo frontmatter. O passo 3 mantém "visão geral C4, modelo de dados e uma ADR por decisão relevante" e o passo 4 (plano de feature) ficou intacto. A linha nova tem as quatro obrigações do pedido (o quê, onde, a pasta de controle como alternativa, o prazo "antes de a etapa fechar"). A troca de "Seu papel é" por "Seu papel:" e a linha em branco removida antes de "Melhoria de fábrica" são só forma.

## Vermelho antes do verde
`bin/forge-testes --vermelho 28135203... --modulos test_forge` não terminou na janela da rodada (módulo inteiro da suíte; sem veredito, não vale como prova). Prova feita à mão no meu clone: `agents/software-architect.md` da base (`git show 28135203:agents/software-architect.md`) no lugar do arquivo do head, rodado o teste novo: `Ran 1 test ... FAILED (failures=1)`; arquivo restaurado por `git checkout` (árvore limpa). O teste cai sem a implementação e passa com ela.

## Mutação no diff
`bin/forge-mutante tests/mutantes/v049-arquiteto-desenho-duravel.json` (spec ae97b0ae5a50...): o semáforo da máquina saiu 3 mas a máquina tinha folga (load1/nproc 0.00, 9.8 GB livres) e a rodada seguiu sem recusa. Saída: `morreu · agents/software-architect.md:14`, rc=0. O mutante apaga a linha nova do passo 3 e o teste novo cai.
Cobertura: `bin/forge-mutante --cobertura --base 2813520331833b66f82433fae3f4d73ba0b57b7d` sem linha de guarda descoberta (só a linha `base=… mb=… rev=…`). O diff não muda condição de código, só texto de agente; a única guarda é a linha do passo 3, coberta pelo mutante declarado.

## Janela de carga
Rodadas curtas de unittest e uma rodada de mutante: `load1/nproc 0.00` lido pelo próprio `forge-mutante` no início, 9.8 GB livres; sem E2E nem velocidade a medir.

## Bordas e sondas
- Teste com guarda de suíte vazia: o teste exige exatamente 1 linha com "scratchpad" no trecho do passo 3 em diante; um scratchpad duplicado, ou apagado, derruba (a mensagem mostra o trecho).
- Fronteira que o teste não prende: a pasta do passo 3 é aceita se qualquer um dos trechos estiver na mesma linha, em qualquer ordem; aceitável para texto de agente (a ordem não carrega obrigação).
- Passo 4 e 5 do agente, limites e "Segurança e entrega" intactos no diff.
- Sem UI, API nem acessibilidade no escopo; nenhum E2E aplicável.
- Neutralidade, vigia e nomes: nada específico de projeto no diff.
