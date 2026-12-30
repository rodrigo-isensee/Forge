---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-ci-local-rede-neutra
commit: 96d47285c49020382ebb03d837286e0e6ca8eecb
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052 E900.1091 (PR 1998, volta 1 da conferência local)

Revalidação do que mudou de `3f50e04f856647c4de7fedc2676f2d933966bab6` a `96d47285c49020382ebb03d837286e0e6ca8eecb`, sobre o parecer anterior deste papel. O nome da base passa a ir codificado no endereço, o achado anterior está fechado e o nome comum segue lido igual.

afrouxamento real: não. A mudança codifica o nome da base e faz a conferência deixar de obedecer a mais estado local da cópia; nos testes só entram casos e uma resposta a mais no dublê, sem asserção retirada; o check `catraca` do sha está verde.

Linha de prova do CI. Os checks do sha que não passaram são `bateria (pareceres)` e `bateria`, que esperam o parecer.

- ci: 96d47285c49020382ebb03d837286e0e6ca8eecb verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nome da base codificado no endereço (achado anterior) | `test_nome_da_base_no_endereco` e sonda abaixo | `#`, `%`, barra | passou |
| Nome comum de base lido igual | sonda abaixo e `test_copia_honesta` | sem barra, com barra, ponto, hífen e sublinhado | passou |
| Base informada vale mesmo que a do remoto já tenha andado | `test_base_que_anda_depois_da_leitura_do_gh` | corrida entre leitura e busca | passou |
| Commits e arquivos são os do PR, no script e nos passos | os cinco testes novos do estado local da cópia | troca, enxerto, índice de commits, seleção de arquivos | passou |

## Achado anterior, os dois heads lado a lado
Mesmo repositório descartável e mesmo `gh` substituto, com `--publicar` e um PR que mexe na própria bateria (o certo é recusar).

| Nome da base | `3f50e04f8` | `96d47285c` |
|---|---|---|
| `develop`, `melhoria/x`, `release-1.0_x` | recusa (base certa) | recusa (base certa) |
| `versao/2#x`, `versao/3%23x` | publica o status (base errada) | recusa (base certa) |

No head, `a@b`, `a+b`, `a&b=c` e um nome acentuado também saem codificados e leem a base certa. No head anterior o substituto trata todo nome cru como outra referência, então esses quatro não valem como defeito dele.

No GitHub real, só em leitura: `git/ref/heads/develop` responde a referência, e o nome desta branch com o hífen escrito como `%2D` responde a mesma referência dela. O servidor decodifica o endereço.

## Estado local da cópia
- Cópia honesta com checkout esparso em modo cone: no anterior o passo via só a seleção da cópia; no head vê a árvore inteira do PR. Nos dois sai `success`, sem stderr, e a cópia do usuário fica com a mesma seleção, os mesmos arquivos e `status` limpo. A diferença é a esperada da mudança.
- O ambiente novo dos passos não chega à suíte que eles rodam: `tests/ambiente_git.py` tira as duas variáveis de objetos na carga (lido no código, não rodei outros módulos).
- Merge do head sobre `origin/develop` (`1e35fd51d`) simulado sem conflito.

## Vermelho antes do verde
`bin/forge-testes --vermelho 3f50e04f856647c4de7fedc2676f2d933966bab6 --modulos test_ci_local_rede_neutra` (rodada como root):

```
vermelho: base=3f50e04f8566 head=96d47285c490 módulos=test_ci_local_rede_neutra (restrito por --modulos)
revertidos à base: docs/qa/v052-ci-local-rede-neutra.md, docs/reviews/v052-ci-local-rede-neutra.md, docs/security/v052-ci-local-rede-neutra.md, scripts/ci-local
contagem: não prova (passa na base)=16; prova (asserção)=6
```

Provam por asserção: o do nome da base, o do commit trocado, o do histórico enxertado, o do índice de commits, o da seleção de arquivos e o do git dos passos. O da base que anda passa no anterior: guarda o que já valia. No head, o módulo rodou 22 testes, todos verdes.

## Mutação
`bin/forge-mutante --cobertura --base 3f50e04f856647c4de7fedc2676f2d933966bab6` saiu com 0. A rodada é a do CI do mesmo sha: os três checks `mutação (specs do diff)` passaram. As guardas novas do estado local são declaradas nas constantes; a linha que as aplica no git do script não tem mutante próprio, e um mutante de constante só morre se ela aplicar. Não rodei a mutação nem a suíte aqui.

## Não verificado
A conferência não foi rodada sobre um PR de verdade nem publicou status. Não há no repositório real branch com `#` ou `%` para repetir a medida com o nome codificado.
