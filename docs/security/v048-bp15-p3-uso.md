---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p3-uso
commit: 9966198c6bc5ff9d9e48bfa733deb6582cb2a015
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.1185, PR 1116, BP15 P3 eventos de uso)

Gatilhos: dados-pessoais (telemetria de uso no modelo de projeto; `gatilhos_seguranca` do desenho BP15, P3).

## Escopo lido
Diff `e38e7371...9966198c` inteiro: `templates/projeto/docs/devops/uso.md:1-29` (novo), `templates/projeto/docs/engineering/praticas.md:33`, `skills/observabilidade-incidentes/SKILL.md:11-29`, `tests/test_modelo_uso.py:1-60` (novo), `bin/forge-testes:191`, `changelog.d/v048-bp15-p3-uso.md:1-2`. Referência: desenho `bp15-entrega-de-produto.md`, linha P3 e o caso de abuso P3.

- ci: 9966198c6bc5ff9d9e48bfa733deb6582cb2a015 verde

## Conclusão
- Lista de permitidos como lista fechada: `uso.md:5` faz de qualquer campo fora dos permitidos achado bloqueante, e `praticas.md:33` leva isso à leitura do review. O caso de abuso P3 do desenho (evento com e-mail, IP ou hash de ID) cai nessa regra e na lista de proibidos (`uso.md:18-21`); `tests/test_modelo_uso.py:33-43` prova a presença dos cinco mínimos e que nenhum deles está nos permitidos (rodado localmente: 5 testes, OK).
- Hash de identificador proibido com o motivo (`uso.md:21`) e "nem cifrado, nem truncado" (`uso.md:17`): fecha a pseudonimização reversível.
- Terceiro pago: `uso.md:28` manda a leitura ser local, sem painel nem serviço hospedado, citando custo e dado de usuário em terceiro, salvo ADR (`R-CUSTO`). Suficiente.
- Combinação de campos: `funcao`, `resultado`, faixa de `duracao`, `versao` e `dia` não identificam pessoa por si; com o agregado diário, a reidentificação por contagem baixa não tem caminho realista sem um identificador. O escape está no envelope do log e no valor de `funcao` (abaixo).
- `bin/forge-testes:191` só inclui o teste no grupo de conteúdo. Sem superfície executável nova; varredura de segredos sem ferramenta no PATH, diff lido à mão, sem credencial.

## Achados
- A1 (bloqueante) templates/projeto/docs/devops/uso.md:27 · o evento vai ao log cuja linha já traz hora e id da requisição (skills/observabilidade-incidentes/SKILL.md:11): hora fina e id ligam o uso à linha de acesso com IP ou usuário. Dizer que o evento sai sem id de requisição, rastreio ou correlação e só com o dia.
- A2 (recomendado) templates/projeto/docs/devops/uso.md:10 · `funcao` não diz que é nome fixo no código: a escolha comum é a URL ou a rota preenchida, que leva id de usuário, parâmetro de busca ou e-mail no caminho. Uma frase: nome constante, nunca URL, rota com valor nem parâmetro.
- A3 (recomendado) templates/projeto/docs/devops/uso.md:29 · sem ADR, o evento bruto fica pelo prazo do log, que o modelo não fixa: a retenção sugerida não vale até alguém decidir. Uma frase: sem ADR, vale o padrão (o bruto sai na agregação diária ou na rotação do log, o que vier antes).

## Sondas

## Detalhe dos achados
- **A1.** Evidência: `uso.md:14` promete `dia` "sem hora", mas `uso.md:27` e `SKILL.md:20` põem o evento "no mesmo log", cuja linha tem, por `SKILL.md:11`, nível, hora e id da requisição. O logger estruturado acrescenta esses campos sozinho; quem revisa vê só `funcao`, `resultado` etc. na chamada e aprova. Caminho de ataque: quem lê o log (operador, ou quem obtém o log por vazamento ou backup) junta o `evento=uso` pela hora e pelo id da requisição à linha de acesso do proxy ou da aplicação, que tem IP, sessão ou usuário: o perfil de uso por pessoa reaparece, contra a própria lista de proibidos. Severidade: média (dado pessoal derivado, exige acesso ao log). Correção mínima, em `uso.md` "Onde fica" (uma linha) e na lista de proibidos (um item): "o evento de uso sai sem o id da requisição e sem a hora do envelope (só `dia`); se o logger não deixa tirar, o evento vai a um log próprio" e "identificador de requisição, de rastreio ou de correlação". Esforço P. Dono: `devops-engineer`.
- **A2.** Evidência: `uso.md:10` "nome da função ou da tela usada". Caminho: o projeto usa o caminho da requisição como nome (`/usuarios/123/perfil`, `/busca?q=...`), e o identificador ou o texto digitado entra pelo valor de um campo permitido, que a lista fechada não pega. Severidade: baixa. Correção: uma frase no item. Esforço P. Dono: `devops-engineer`.
- **A3.** Evidência: `uso.md:29`. Caminho: projeto sem ADR guarda o bruto indefinidamente; com A1 aberto, isso é histórico de uso por pessoa. Severidade: baixa. Correção: uma frase. Esforço P. Dono: `devops-engineer`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff e o teste novo rodado localmente; sem varredor de segredos nem SAST no PATH (lacuna do ambiente, sem impacto: só texto e teste estrutural).
