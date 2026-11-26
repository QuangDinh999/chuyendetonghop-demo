<?php

namespace Tests\Feature;

use App\Models\Category;
use App\Models\Role;
use App\Models\RoleName;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use Illuminate\Testing\TestResponse;
use Tests\TestCase;

class HelpdeskApiTest extends TestCase
{
    use RefreshDatabase;

    private const API = '/api/v1';

    private const PASSWORD = 'test-password-only';

    protected function setUp(): void
    {
        parent::setUp();

        config(['jwt.secret' => str_repeat('a', 32), 'helpdesk.admin_password' => self::PASSWORD]);
        $this->seed();
    }

    public function test_authentication_rotates_tokens_and_revokes_sessions(): void
    {
        $this->getJson(self::API.'/auth/me')->assertUnauthorized()->assertJsonPath('code', 'UNAUTHENTICATED');
        $this->withToken('bm90LWpzb24.e30.AA')->getJson(self::API.'/auth/me')->assertUnauthorized();
        $this->postJson(self::API.'/auth/login', ['login' => 'admin', 'password' => 'wrong'])
            ->assertUnauthorized()->assertJsonPath('code', 'INVALID_CREDENTIALS');
        $this->call('POST', self::API.'/auth/login', [], [], [], ['CONTENT_TYPE' => 'application/json'], '{')
            ->assertBadRequest()->assertJsonPath('code', 'BAD_REQUEST');

        $admin = User::where('username', 'admin')->firstOrFail();
        $tokens = $this->login($admin->email)->assertJsonMissingPath('data.user.passwordHash')->json('data');
        $this->assertDatabaseHas('refresh_tokens', ['token_hash' => hash('sha256', $tokens['refreshToken'])]);
        $this->withToken($tokens['refreshToken'])->getJson(self::API.'/auth/me')->assertUnauthorized();
        $this->withToken($tokens['accessToken'])->getJson(self::API.'/auth/me')
            ->assertOk()->assertJsonPath('data.username', 'admin');

        $new = $this->postJson(self::API.'/auth/refresh', ['refreshToken' => $tokens['refreshToken']])->assertOk()->json('data');
        $this->assertNotSame($tokens['refreshToken'], $new['refreshToken']);
        $this->postJson(self::API.'/auth/refresh', ['refreshToken' => $tokens['refreshToken']])
            ->assertUnauthorized()->assertJsonPath('code', 'INVALID_REFRESH_TOKEN');

        $this->withToken($new['accessToken'])->postJson(self::API.'/auth/logout', ['refreshToken' => $new['refreshToken']])->assertOk();
        $this->postJson(self::API.'/auth/logout', ['refreshToken' => $new['refreshToken']])->assertOk();
        $this->postJson(self::API.'/auth/refresh', ['refreshToken' => $new['refreshToken']])->assertUnauthorized();

        $otherSession = $this->login('admin')->json('data');
        $this->withToken($new['accessToken'])->postJson(self::API.'/auth/logout-all')->assertOk();
        $this->postJson(self::API.'/auth/refresh', ['refreshToken' => $otherSession['refreshToken']])->assertUnauthorized();

        $anotherSession = $this->login('admin')->json('data');
        $this->withToken($anotherSession['accessToken'])->putJson(self::API.'/auth/change-password', [
            'currentPassword' => self::PASSWORD, 'newPassword' => ' new-password ',
        ])->assertOk();
        $this->postJson(self::API.'/auth/refresh', ['refreshToken' => $anotherSession['refreshToken']])->assertUnauthorized();
        $this->login('admin', ' new-password ');
    }

    public function test_admin_manages_accounts_and_reference_data(): void
    {
        $adminToken = $this->login('admin')->json('data.accessToken');
        $this->withToken($adminToken);
        $employeeRole = $this->getJson(self::API.'/roles')->assertOk()->assertJsonCount(3, 'data')
            ->json('data.0.id');
        $department = $this->postJson(self::API.'/departments', ['code' => 'OPS', 'name' => 'Vận hành'])->assertCreated()->json('data.id');
        $this->getJson(self::API."/departments/$department")->assertOk()->assertJsonPath('data.isActive', true);
        $this->getJson(self::API.'/departments?keyword=ops&page=0&size=1')->assertOk()
            ->assertJsonPath('page.number', 0)->assertJsonPath('page.totalElements', 1);
        $this->patchJson(self::API."/departments/$department", ['name' => 'Operations'])->assertOk()->assertJsonPath('data.name', 'Operations');

        $account = $this->postJson(self::API.'/users', [
            'username' => 'employee', 'email' => 'employee@example.test', 'password' => self::PASSWORD,
            'fullName' => 'Nhân viên', 'departmentId' => $department, 'roleIds' => [$employeeRole],
        ])->assertCreated()->assertJsonPath('data.isActive', true)->json('data.id');
        $this->assertTrue(Hash::check(self::PASSWORD, User::findOrFail($account)->password_hash));
        $this->getJson(self::API."/users/$account")->assertOk()->assertJsonPath('data.department.id', $department);
        $this->getJson(self::API."/users?roleId=$employeeRole&isActive=true&keyword=EMPLOYEE")
            ->assertOk()->assertJsonPath('page.totalElements', 1);
        $this->patchJson(self::API."/users/$account", ['phone' => '0123456789', 'username' => 'employee'])
            ->assertOk()->assertJsonPath('data.phone', '0123456789');
        $this->putJson(self::API."/users/$account/roles", ['roleIds' => [$employeeRole, $employeeRole]])
            ->assertOk()->assertJsonCount(1, 'data.roles');
        $this->putJson(self::API."/users/$account/roles", ['roleIds' => [999999]])
            ->assertUnprocessable()->assertJsonPath('code', 'INVALID_DATA');
        $this->getJson(self::API."/users/$account")->assertOk()->assertJsonPath('data.roles.0.id', $employeeRole);

        $this->postJson(self::API.'/categories', ['code' => 'ARCHIVE', 'name' => 'Archived', 'isActive' => false])->assertCreated();
        $employeeTokens = $this->login('employee')->json('data');
        $this->withToken($employeeTokens['accessToken'])->getJson(self::API.'/users')->assertForbidden();
        $this->getJson(self::API.'/categories?isActive=false')->assertForbidden();
        $this->getJson(self::API.'/categories?keyword=ARCHIVE')->assertOk()->assertJsonCount(0, 'data');

        $this->withToken($adminToken)->patchJson(self::API."/users/$account/status", ['isActive' => false])->assertOk();
        $this->withToken($employeeTokens['accessToken'])->getJson(self::API.'/auth/me')
            ->assertForbidden()->assertJsonPath('code', 'ACCOUNT_DISABLED');
        $this->postJson(self::API.'/auth/refresh', ['refreshToken' => $employeeTokens['refreshToken']])->assertUnauthorized();

        $admin = User::where('username', 'admin')->firstOrFail();
        $this->withToken($adminToken)->patchJson(self::API."/users/$admin->id/status", ['isActive' => false])
            ->assertConflict()->assertJsonPath('code', 'LAST_ACTIVE_ADMIN');
        $this->putJson(self::API."/users/$admin->id/roles", ['roleIds' => [$employeeRole]])->assertConflict();
        $this->postJson(self::API.'/departments', ['code' => 'OPS', 'name' => 'Trùng mã'])
            ->assertUnprocessable()->assertJsonPath('code', 'VALIDATION_ERROR');
    }

    public function test_ticket_workflow_applies_permissions_and_records_history(): void
    {
        $employee = User::factory()->create();
        $stranger = User::factory()->create();
        $technician = User::factory()->create();
        $technician->roles()->sync([Role::where('name', RoleName::Technician->value)->firstOrFail()->id]);
        $employeeToken = $this->login($employee->username, 'password')->json('data.accessToken');
        $strangerToken = $this->login($stranger->username, 'password')->json('data.accessToken');
        $technicianToken = $this->login($technician->username, 'password')->json('data.accessToken');
        $adminToken = $this->login('admin')->json('data.accessToken');

        $payload = [
            'title' => 'Printer error', 'description' => 'The printer is offline',
            'categoryId' => Category::where('code', 'PRINTER')->firstOrFail()->id,
            'priority' => 'MEDIUM', 'requesterId' => $stranger->id,
        ];

        $this->withToken($employeeToken)->postJson(self::API.'/tickets', array_replace($payload, ['priority' => 'URGENT']))
            ->assertUnprocessable()->assertJsonPath('code', 'PRIORITY_NOT_ALLOWED');
        $ticket = $this->postJson(self::API.'/tickets', $payload)->assertCreated()->assertJsonPath('data.status', 'NEW')
            ->assertJsonPath('data.requester.id', $employee->id)->assertJsonPath('data.assignee', null)->json('data');
        $this->assertMatchesRegularExpression('/^HD-\d{4}-\d{6,}$/', $ticket['ticketCode']);
        $path = self::API.'/tickets/'.$ticket['id'];

        $this->withToken($strangerToken)->getJson($path)->assertForbidden();
        $this->getJson(self::API.'/tickets')->assertOk()->assertJsonCount(0, 'data');
        $this->withToken($technicianToken)->getJson(self::API.'/tickets?keyword=printer&status=NEW')
            ->assertOk()->assertJsonPath('data.0.id', $ticket['id']);
        $this->withToken($employeeToken)->patchJson($path, ['title' => 'New printer error'])
            ->assertOk()->assertJsonPath('data.title', 'New printer error');
        $this->patchJson($path.'/assignee', ['assigneeId' => $technician->id])->assertForbidden();
        $this->patchJson($path.'/status', ['status' => 'CANCELLED'])->assertUnprocessable();

        $this->withToken($technicianToken)->patchJson($path.'/assignee', ['assigneeId' => $technician->id])
            ->assertOk()->assertJsonPath('data.status', 'ASSIGNED');
        $this->withToken($adminToken)->patchJson($path.'/assignee', [])
            ->assertUnprocessable()->assertJsonPath('code', 'INVALID_ASSIGNEE');
        $this->withToken($adminToken)->patchJson($path.'/assignee', ['assigneeId' => null])
            ->assertOk()->assertJsonPath('data.status', 'NEW')->assertJsonPath('data.assignee', null);
        $this->withToken($technicianToken)->patchJson($path.'/assignee', ['assigneeId' => $technician->id])->assertOk();
        $this->patchJson($path, ['dueAt' => '2027-01-03T09:30:00+07:00'])
            ->assertOk()->assertJsonPath('data.dueAt', '2027-01-03T02:30:00+00:00');
        $this->patchJson($path.'/status', ['status' => 'COMPLETED'])->assertConflict()->assertJsonPath('code', 'INVALID_STATUS_TRANSITION');
        $this->patchJson($path.'/status', ['status' => 'IN_PROGRESS'])->assertOk();
        $this->patchJson($path.'/status', ['status' => 'WAITING_FOR_USER'])->assertOk();
        $this->postJson($path.'/comments', ['content' => 'Internal note', 'isInternal' => true])->assertCreated();
        $this->getJson($path)->assertOk()->assertJsonPath('data.firstRespondedAt', null);
        $this->postJson($path.'/comments', ['content' => 'Please send more information'])->assertCreated();
        $this->assertNotNull($this->getJson($path)->assertOk()->json('data.firstRespondedAt'));

        $this->withToken($employeeToken)->postJson($path.'/comments', ['content' => 'Internal', 'isInternal' => true])->assertForbidden();
        $this->postJson($path.'/comments', ['content' => 'Here are the printer details'])->assertCreated();
        $this->getJson($path.'/comments')->assertOk()->assertJsonCount(2, 'data')
            ->assertJsonPath('page.totalElements', 2)->assertJsonMissing(['content' => 'Internal note']);
        $this->getJson($path)->assertOk()->assertJsonPath('data.status', 'IN_PROGRESS');

        $this->withToken($technicianToken)->patchJson($path.'/status', ['status' => 'COMPLETED'])
            ->assertOk()->assertJsonPath('data.status', 'COMPLETED')->assertJsonStructure(['data' => ['resolvedAt']]);
        $this->postJson($path.'/comments', ['content' => 'Follow-up'])->assertConflict()->assertJsonPath('code', 'TICKET_NOT_EDITABLE');
        $this->getJson($path.'/history')->assertOk()->assertJsonPath('data.0.action', 'CREATED')
            ->assertJsonFragment(['fieldName' => 'status', 'oldValue' => 'WAITING_FOR_USER', 'newValue' => 'IN_PROGRESS'])
            ->assertJsonFragment(['fieldName' => 'status', 'newValue' => 'COMPLETED']);
        $this->assertDatabaseHas('tickets', ['id' => $ticket['id'], 'status' => 'COMPLETED']);

        $another = $this->withToken($employeeToken)->postJson(self::API.'/tickets', $payload)->assertCreated()->json('data.id');
        $this->patchJson(self::API."/tickets/$another/status", ['status' => 'CANCELLED', 'reason' => 'Printer works again'])
            ->assertOk()->assertJsonPath('data.status', 'CANCELLED');
        $this->assertDatabaseHas('ticket_histories', ['ticket_id' => $another, 'description' => 'Printer works again']);
    }

    private function login(string $login, string $password = self::PASSWORD): TestResponse
    {
        return $this->postJson(self::API.'/auth/login', compact('login', 'password'))->assertOk();
    }
}
