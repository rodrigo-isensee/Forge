---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-rede-do-forge-check
commit: 35f9e2363935a76f464d23892fe5a53f8c535485
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-24
---
# QA: v052, rede do git do forge-check pela configuração do usuário (E900.61 e E900.85, PR 1743)

- ci: 35f9e2363935a76f464d23892fe5a53f8c535485 verde
  (`gh pr checks 1743`: suíte nas 10 partes, mutação nas 3 specs, instalação e catraca de conferência verdes; pendentes só a espera do parecer e a do rótulo)

## Achados
- A1 (recomendado) bin/forge_pareceres.py:444 · a variável de protocolos fixada aqui vence a config do usuário: `protocol.<x>.allow=never` (ou `protocol.allow=never`), que na base barrava `ls-remote` e `fetch`, deixa de valer nos dois para http e arquivo (medido); ssh e https estão na mesma lista
- A2 (recomendado) bin/forge_pareceres.py:446 · o aviso só mascara a conta do nome da chave na forma `//conta@`; com barra na senha, sem o esquema na URL ou com o segredo no parâmetro da URL, o nome sai inteiro. Valor de chave nunca sai

## Afrouxamento
afrouxamento real: não. Nenhuma guarda, teste ou regra da fábrica sai ou enfraquece, e a config da cópia passa a poder menos. Há uma exceção de comportamento, o A1: uma restrição de protocolo que o próprio usuário definiu deixa de valer nesses dois comandos.

## Respostas do brief

| Pergunta | Resposta medida (base x head, servidor local) |
|---|---|
| ssh | Igual: ssh padrão, `core.sshCommand` do usuário e por `includeIf`; `GIT_SSH_COMMAND` é ignorada nos dois lados. Com a chave também na cópia, o head usa a do usuário |
| https e ajudante de credencial | Igual: ajudante geral, por endereço, com `credential.username`, por `GIT_CONFIG_COUNT` e função de shell, em https com certificado de teste e em http |
| Proxy e `insteadOf` | Igual: `http.proxy`, `http_proxy`, `insteadOf` global e por `GIT_CONFIG_PARAMETERS`; `http.<url>.extraheader` da cópia segue |
| Chave só na config da cópia | Deixa de valer; quando o comando falha, uma linha diz o nome da chave e o que fazer. Seguido o conselho (config global ou `includeIf`), o comando volta a funcionar (ajudante e comando de ssh). Sem falha, sem aviso; sem chave própria, sem aviso |
| Segredo no aviso | Valor nunca sai; nome, ver A2 |
| Prazo e servidor mudo | Claro e igual no tempo (5 s): `git: tempo esgotado (5 s) em ...`, mais a linha da chave quando a cópia a define. Porta fechada: código 128 nos dois lados |
| `brief gerar`, `brief selar`, `pr`, `entrega` | Saída idêntica na base e no head em repositório de brinquedo, inclusive com o servidor fora e mudo. Única diferença, a esperada: com um comando de ssh quebrado só na cópia, o `brief gerar` do head alcança o remoto com o ssh do usuário (a base dizia "sem rede") |
| Cada guarda com mutante | Sim: `forge-mutante --cobertura` lista as condições mudadas como cobertas; as três specs passaram no CI deste commit. Um deles cai por erro, não por asserção (o que tira o aviso do prazo esgotado, `bin/forge-check:712`), na própria linha da guarda |

Mudanças de comportamento declaradas e conferidas: `git://` e transporte por programa param nos dois comandos, sem aviso quando são do usuário (está no fragmento). `uploadpack` só na cópia é ignorado mesmo quando o remoto é alcançado, sem aviso, porque o comando não falha.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.61: a cópia não define a rede | `RedeDoUsuario`, um caso por chave; sonda nos dois lados | include, worktree, nome fora do UTF-8, clone parcial, submódulo | passou |
| E900.61: a rede do usuário e do ambiente segue | `RedeDoUsuario` (ssh, ambiente, `insteadOf`, proxy, cabeçalho); sonda | as duas formas de config no ambiente | passou, salvo A1 |
| E900.61: aviso na falha, com o nome da chave | `RedeDoUsuario` (aviso, prazo, sem chave); sonda | prazo esgotado, apelido comum | passou, ressalva A2 |
| E900.61: falha na leitura da config fecha | `test_leitura_da_config_que_falha_fecha` | saída 2 e morte por sinal | passou |
| E900.85: cópia de teste leva o módulo, mapa e fragmento | `tests.test_brief_forma_aceita` | n/a | passou |

## Cenários e resultado real
- **Testes do diff:** `tests.test_git_neutro`, `tests.test_forge_pareceres` e `tests.test_brief_forma_aceita`: 311 testes, OK, 1 pulado.
- **Volta do review e da segurança:** o que os pareceres do commit 9ec3012 pediram está no head (arquivo copiado pelo teste, mapa do `forge-testes`, comentários, frase do fragmento).
- **Custo:** um processo git a mais por comando de rede. 120 `ls-remote` por lado, duas rodadas sob estrangulamento de CPU: mediana 10,3 para 18,4 ms e 12,9 para 52,2 ms; p90 de 84 a 91 ms nos dois lados. A mediana oscila com a carga e não serve de medida fina. Nos comandos do dia a dia a diferença fica dentro de 1 s, para os dois lados. Janela da segunda rodada (`cpu.stat`): uso 551543 s para 551600 s, estrangulado 528686 s para 528728 s.
- **Mutação local:** `bin/forge-mutante` recusou três vezes antes de rodar (CPU estrangulada e menos de 4 GB livres). A prova é a mutação do CI, verde nas três specs.
- **Git medido:** 2.53.0; outra versão não foi medida.

## Vermelho antes do verde
`bin/forge-testes --vermelho 7fefdd11cd33f4d4df2269402ebb65380c6459d5 --modulos test_git_neutro.RedeDoUsuario,test_forge_pareceres.GitLidoSemProgramaDaCopia`, saída 0:

```
vermelho: base=7fefdd11cd33 head=35f9e2363935 módulos=test_git_neutro.RedeDoUsuario,test_forge_pareceres.GitLidoSemProgramaDaCopia (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, bin/forge_pareceres.py, changelog.d/v052-rede-do-forge-check.md, docs/reviews/v052-rede-do-forge-check.md, docs/security/v052-rede-do-forge-check.md
contagem: não prova (passa na base)=40; prova (API ausente)=1; prova (asserção)=18
```

Os que passam na base são os casos antigos da classe de `test_forge_pareceres` e três de preservação (cabeçalho http, `insteadOf` e proxy, falha sem aviso). Nenhum cai no head.
