---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-por-projeto
commit: fb780e25da3df8156ad267b2f399776e8d989e63
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-23
---
# Review de devops: a pasta das âncoras separada por projeto (PR 1669, E1.3438)

## Achados

- A1 (recomendado) bin/forge-copia:668 · a promoção real fora do sandbox (§9 do desenho) não foi executada: não há espera no estado real e a criação está desligada. Fazê-la com uma cópia de ponta a ponta antes de religar a espera automática.

## Detalhes
Aprovado. Afrouxamento real: **não**. O diff não remove guarda nem teste para passar, a catraca do head está verde e o PR não leva rótulo.

- ci: fb780e25da3df8156ad267b2f399776e8d989e63 verde

O run de CI desse sha concluiu com sucesso; o do head com os três pareceres (b76e9a0a) também, com o diff só em docs/reviews/, docs/qa/ e docs/security/.

### Pipeline, release e estação
Nada no diff toca `.github/`, `Dockerfile*`, `compose*`, IaC, `scripts/` ou `hooks/`. Muda `bin/forge-copia`, o teste dele, duas specs de mutante e o fragmento em `changelog.d/`. `actionlint` e `zizmor` não se aplicam (sem workflow). Estado real desta máquina: `~/.local/state/forge/deps` e `~/.forge-contrib/deps` não existem, então não há âncora a migrar.

### O caminho da casa dentro e fora do sandbox
Os dois lados derivam a casa só de caminho real: o `--instalar` pelo caminho da cópia, o `deps --selar` pelo `HOME/.forge-contrib` (Forge) ou pela raiz do projeto. Rodado dentro do sandbox, com as funções do head e a casa real do Forge:

- lado do selar: casa `/workspaces/.forge-contrib`, pasta `/root/.local/state/forge/deps/c0b94d28aa6de2f2`;
- lado do instalar, com a cópia vista por `/root/.forge-contrib/wt/x` (link) e por `/workspaces/.forge-contrib/wt/x`: a mesma casa e o mesmo id;
- `deps --selar --seco` dentro do sandbox: rc=2, "só roda fora do sandbox";
- `python3 -m unittest tests.test_forge_copia_deps`: 106 testes, OK (promoção em HOME e estado temporários).

**Não executado, só roda fora do sandbox.** O dono, num terminal do contêiner fora da sessão (só leitura do estado; o clone vai para uma pasta temporária, para não rodar código de cópia que o agente escreve):

```bash
T=$(mktemp -d)
git clone -q https://github.com/rodrigo-isensee/Forge.git "$T/f"
git -C "$T/f" checkout -q fb780e25da3df8156ad267b2f399776e8d989e63
python3 -I -c 'import os,runpy,sys; sys.dont_write_bytecode=True; b=sys.argv[1]; sys.path.insert(0,os.path.dirname(b)); m=runpy.run_path(b,run_name="fc"); c=m["raiz"](sys.argv[2]); print(c, m["pasta_das_ancoras"](c))' "$T/f/bin/forge-copia" /workspaces/Forge
```

Saída esperada, uma linha:

```
/workspaces/.forge-contrib ['/root/.local/state/forge', 'deps', 'c0b94d28aa6de2f2']
```

Outra casa ou outro id é o critério de reversão do §9. Outra pasta de estado só com o mesmo id indica `XDG_STATE_HOME` diferente entre os dois lados, o que já valia antes deste PR.

**Também não executada: a promoção real** (`deps --selar` sem `--seco` sobre uma espera criada por uma cópia). A preparação de um projeto temporário com dependências de verdade foi recusada pelo hook de conformidade (`R-CONFORMIDADE`, pela palavra do comando do gerenciador de pacotes na linha); não contornei. Hoje o risco não tem efeito: nenhuma espera nasce sozinha (E1.3411).

## Custo e rollback
Sem recurso novo nem job novo (`R-CUSTO`); a suíte ganhou poucos testes do mesmo arquivo, que rodou em 73 s nesta máquina.

Volta: reverter o commit fb780e25 (`git revert`). O patch inverso aplica limpo no head. Provado em pasta temporária, com o `bin/` anterior ao commit e a âncora no lugar novo:

- a cópia funciona: não usa o modelo ("falta o modelo ou a âncora") e instala a própria;
- o `deps --selar` antigo recusa a chave que tem modelo ("o modelo ou a âncora da chave já existe") e não toca a âncora nova.

Ou seja, a volta não quebra cópia, mas uma chave promovida no layout novo perde a economia até alguém apagar `<casa>/deps/<chave>`. Sem promoção feita, como hoje, não sobra nada.
