---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-aviso-com-teste
commit: ad7aa7ca8bfcf167730678681eeef17146e5152d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052-esperar-aviso-com-teste (PR 1771, E900.183)

- ci: ad7aa7ca8bfcf167730678681eeef17146e5152d verde

afrouxamento real: não. Contra a develop (base 26e2059e), o diff acrescenta um caso de teste, a spec de mutantes e o fragmento, e troca o ambiente herdado do auxiliar de `LacoDoPr` por um montado na hora. Nenhum teste saiu, nenhuma asserção mudou e o texto das skills é o mesmo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| aviso ao lado de um pass sai verde nos dois laços | caso novo de `tests/test_esperar_estado.py` e sonda | linha sem tabulação | passou |
| aviso ao lado de um fail sai vermelho | sonda | falha não se esconde atrás do aviso | passou |
| aviso sozinho não sai verde | sonda | lista sem nenhum `pass` | passou |
| o caso cai sem a guarda, em cada laço | guarda retirada ou enfraquecida numa cópia | `skills/esperar-estado/SKILL.md` e `envio-longo.md` | passou |
| o caso passa repetido | 40 rodadas | instabilidade | passou |
| o resultado não depende do ambiente de quem chama | módulo com ambiente limpo e com variáveis estranhas | ambiente herdado | passou |
| nada sai para a rede | `gh` canário atrás do falso e proxy morto | rede | passou |

## Cenários e resultado real
Sonda própria: os blocos das duas skills, rodados no bash com `gh` e `sleep` falsos (mawk 1.3.4). Mesmo resultado nos dois laços, salvo onde indicado.

| Saída do `gh pr checks` | Resultado |
|---|---|
| aviso antes do pass; aviso depois do pass | `fim=checks:0` |
| aviso, linha vazia, endereço e pass | `fim=checks:0` |
| aviso e fail; aviso, pass e fail | `fim=checks:1` |
| aviso sozinho | `fim=checks:1` |
| aviso, pass e espera de parecer | `fim=checks:3` |
| aviso e só check pulado | `fim=checks:1` |
| aviso e pendente | segue esperando: `fim=teto` no laço com teto; no longo, `fim=MERGED` quando o estado muda |
| aviso com tabulação junto de pass | `fim=checks:1` (lido como check; erra para o vermelho, limite já declarado no PR) |

**Sem a guarda.** Em cada um dos dois laços, retirada a guarda `NF>1` ou trocada por `NF>0`, o caso novo cai, e só o subteste do laço alterado falha (`longo=False` para o da `SKILL.md`, `longo=True` para o de `envio-longo.md`). Restaurado o texto, 40 rodadas sem falha. O CI do mesmo sha tem verde o check `mutação (specs do diff)` da spec `tests/mutantes/v052-esperar-aviso-com-teste.json`; o `bin/forge-mutante` não rodou à mão.

**Vermelho contra a base.** O comando não prova nada aqui, como esperado: a guarda já existe na base, e a prova é a retirada dela, acima.

```
bin/forge-testes --vermelho 26e2059ebffcdeb248d0a752151e90c0c2f81590 --modulos test_esperar_estado
contagem: não prova (passa na base)=31
nenhum teste prova a mudança.
```

**Ambiente.** `tests.test_esperar_estado`: 31 testes OK no ambiente da sessão; com só o `PATH` padrão; com `gh` canário e proxy apontando para porta morta; com variáveis estranhas (opções do bash, `IFS`, `LC_ALL`, funções exportadas com o nome de `gh` e `awk`, nomes iguais aos das variáveis do laço); e com essas mais `BASH_ENV`.

**Rede.** O `gh` canário, posto no `PATH` atrás do falso, não foi chamado em nenhuma rodada. O isolamento de rede do sistema (`unshare`) não é permitido nesta máquina e não foi usado.
